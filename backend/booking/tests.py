from datetime import date, time, timedelta
from django.test import TestCase, Client
from django.utils import timezone
from .models import SiteInfo, OpeningHour, Service, Stylist, Appointment
from .scheduling import normalize_phone, phones_match

class SchedulingAndApiTests(TestCase):
    def setUp(self):
        self.client = Client()
        SiteInfo.objects.create(name="Crown & Comb", currency="KSh", buffer_minutes=10)
        for d in range(7):
            OpeningHour.objects.create(weekday=d, opens=time(8,0), closes=time(18,0), closed=False)
        # Tuesday (1) closed for testing closed days
        OpeningHour.objects.filter(weekday=1).update(closed=True)

        self.serv1 = Service.objects.create(category="Barbering", name="Haircut", duration=30, price=500, emoji="✂️", position=1)
        self.serv2 = Service.objects.create(category="Barbering", name="Beard Trim", duration=30, price=400, emoji="🧔", position=2)

        self.stylist1 = Stylist.objects.create(name="Kevin", role="Master Barber", emoji="👨‍🦰", off_days="6") # Sunday off
        self.stylist1.services.set([self.serv1]) # Only offers serv1

        self.stylist2 = Stylist.objects.create(name="Brian", role="Barber", emoji="🧔‍♂️", off_days="")
        self.stylist2.services.set([self.serv1, self.serv2]) # Offers both

    def test_phone_normalization(self):
        self.assertEqual(normalize_phone("+254723123456"), "723123456")
        self.assertEqual(normalize_phone("0723123456"), "723123456")
        self.assertTrue(phones_match("+254723123456", "0723123456"))

    def test_past_date_returns_400(self):
        past_date = (timezone.now().date() - timedelta(days=1)).strftime("%Y-%m-%d")
        resp = self.client.get(f"/api/availability/?date={past_date}&services={self.serv1.id}")
        self.assertEqual(resp.status_code, 400)

    def test_closed_weekday_returns_open_false(self):
        # Tuesday is closed
        today = timezone.now().date()
        days_ahead = (1 - today.weekday()) % 7
        tue_date = today + timedelta(days=days_ahead if days_ahead > 0 else 7)
        date_str = tue_date.strftime("%Y-%m-%d")
        resp = self.client.get(f"/api/availability/?date={date_str}&services={self.serv1.id}")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertFalse(data["open"])

    def test_stylist_lacking_service_excluded(self):
        # Today or valid future date (Monday)
        today = timezone.now().date()
        days_ahead = (0 - today.weekday()) % 7
        mon_date = today + timedelta(days=days_ahead if days_ahead >= 0 else days_ahead + 7)
        date_str = mon_date.strftime("%Y-%m-%d")

        # Requesting both serv1 and serv2. stylist1 only has serv1, so only stylist2 should be eligible.
        resp = self.client.get(f"/api/availability/?date={date_str}&services={self.serv1.id},{self.serv2.id}&stylist=any")
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertTrue(data["open"])
        if data["slots"]:
            slot = data["slots"][0]
            self.assertIn(self.stylist2.id, slot["stylist_ids"])
            self.assertNotIn(self.stylist1.id, slot["stylist_ids"])

    def test_existing_appointment_blocks_overlapping_slots_and_buffer(self):
        today = timezone.now().date()
        days_ahead = (0 - today.weekday()) % 7
        mon_date = today + timedelta(days=days_ahead if days_ahead >= 0 else days_ahead + 7)
        date_str = mon_date.strftime("%Y-%m-%d")

        # Create appointment at 09:00 for stylist2, duration 30 + buffer 10 = 40 mins (blocks 09:00 and 09:30 slots)
        Appointment.objects.create(
            code="ABC123",
            stylist=self.stylist2,
            customer_name="Test User",
            phone="0711223344",
            appt_date=mon_date,
            start_time=time(9,0),
            duration=30,
            total_price=500,
            status="confirmed"
        )

        resp = self.client.get(f"/api/availability/?date={date_str}&services={self.serv1.id}&stylist={self.stylist2.id}")
        data = resp.json()
        times = [s["time"] for s in data["slots"]]
        self.assertNotIn("09:00", times)
        self.assertNotIn("09:30", times)

    def test_stylist_off_day_excluded(self):
        # stylist1 has off_day 6 (Sunday)
        today = timezone.now().date()
        days_ahead = (6 - today.weekday()) % 7
        sun_date = today + timedelta(days=days_ahead if days_ahead >= 0 else days_ahead + 7)
        date_str = sun_date.strftime("%Y-%m-%d")

        resp = self.client.get(f"/api/availability/?date={date_str}&services={self.serv1.id}&stylist={self.stylist1.id}")
        data = resp.json()
        self.assertTrue("error" in data or len(data.get("slots",[])) == 0)
        

    def test_cancelling_frees_slot(self):
        today = timezone.now().date()
        days_ahead = (0 - today.weekday()) % 7
        mon_date = today + timedelta(days=days_ahead if days_ahead >= 0 else days_ahead + 7)

        appt = Appointment.objects.create(
            code="XYZ999",
            stylist=self.stylist2,
            customer_name="Cancel Test",
            phone="0799887766",
            appt_date=mon_date + timedelta(days=10), # far future so cancel within 2h rule doesn't trigger
            start_time=time(10,0),
            duration=30,
            total_price=500,
            status="confirmed"
        )

        resp = self.client.post(f"/api/appointments/{appt.code}/cancel/", {"phone": "0799887766"}, content_type="application/json")
        self.assertEqual(resp.status_code, 200)
        appt.refresh_from_db()
        self.assertEqual(appt.status, "cancelled")

    def test_cancelling_within_2_hours_refused(self):
        now_local = timezone.localtime(timezone.now())
        future_soon = now_local + timedelta(minutes=60)

        appt = Appointment.objects.create(
            code="SOON01",
            stylist=self.stylist2,
            customer_name="Soon Test",
            phone="0711111111",
            appt_date=future_soon.date(),
            start_time=future_soon.time(),
            duration=30,
            total_price=500,
            status="confirmed"
        )

        resp = self.client.post(f"/api/appointments/{appt.code}/cancel/", {"phone": "0711111111"}, content_type="application/json")
        self.assertEqual(resp.status_code, 400)
        self.assertIn("Please call us", resp.json()["error"])

    def test_phone_lookup_with_different_formats(self):
        today = timezone.now().date()
        appt = Appointment.objects.create(
            code="LOOK01",
            stylist=self.stylist2,
            customer_name="Lookup Test",
            phone="+254723999888",
            appt_date=today + timedelta(days=5),
            start_time=time(14,0),
            duration=30,
            total_price=500,
            status="confirmed"
        )

        resp = self.client.get(f"/api/appointments/LOOK01/?phone=0723999888")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json()["code"], "LOOK01")

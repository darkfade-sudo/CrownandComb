from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from datetime import date, timedelta, time
from booking.models import SiteInfo, OpeningHour, Service, Stylist, Appointment

class Command(BaseCommand):
    help = 'Seeds demo data for Crown & Comb'

    def handle(self, *args, **options):
        if SiteInfo.objects.exists():
            self.stdout.write(self.style.WARNING("SiteInfo already exists. Skipping seed."))
            return

        self.stdout.write("Seeding demo data...")

        # SiteInfo
        sinfo = SiteInfo.objects.create(
            name="Crown & Comb",
            tagline="Where every cut is a coronation",
            about="Crown & Comb is Nairobi's premier luxury barbershop and hair salon, offering exquisite grooming, styling, and hair care services in an atmosphere of sophistication and relaxation.",
            address="Westlands, Nairobi, Kenya",
            phone="0712 345 678",
            email="hello@crownandcomb.example",
            currency="KSh",
            buffer_minutes=10
        )

        # Opening hours
        # Mon-Sat 08:00 to 20:00 (0 to 5)
        for w in range(6):
            OpeningHour.objects.create(weekday=w, opens=time(8, 0), closes=time(20, 0), closed=False)
        # Sunday 10:00 to 17:00 (6)
        OpeningHour.objects.create(weekday=6, opens=time(10, 0), closes=time(17, 0), closed=False)

        # Services
        services_data = [
            ("Barbering", "Classic cut", "Traditional haircut tailored to your style", 30, 500, "✂️", 1),
            ("Barbering", "Skin fade", "Precision zero fade with detailed finish", 45, 700, "⚡", 2),
            ("Barbering", "Beard trim and shape", "Sculpting, trimming and razor line-up", 20, 400, "🧔", 3),
            ("Barbering", "Kids cut", "Gentle styling for young gentlemen", 30, 350, "👦", 4),
            ("Barbering", "Cut and beard combo", "Complete hair and beard transformation", 60, 1000, "👑", 5),
            ("Barbering", "Hot towel shave", "Luxurious straight razor shave with hot towels", 30, 600, "🧖", 6),

            ("Hair styling", "Wash and blow-dry", "Refreshing shampoo and professional blowout", 45, 800, "💨", 7),
            ("Hair styling", "Silk press", "Smooth, sleek straightening for natural hair", 90, 2500, "✨", 8),
            ("Hair styling", "Colour", "Full professional hair colouring service", 120, 4500, "🎨", 9),
            ("Hair styling", "Trim and style", "Split end removal and styling finish", 45, 1200, "💇", 10),

            ("Braids and locs", "Cornrows", "Clean straight back or designer cornrows", 90, 1500, "🧵", 11),
            ("Braids and locs", "Box braids", "Neat, long-lasting box braids", 240, 3500, "🌟", 12),
            ("Braids and locs", "Loc retwist", "Maintenance and palm rolling for locs", 90, 2000, "🌀", 13),
            ("Braids and locs", "Twists", "Two-strand twists with precision parting", 150, 3000, "🌿", 14),

            ("Treatments", "Deep conditioning", "Intense moisture restoration treatment", 45, 1500, "💧", 15),
            ("Treatments", "Scalp treatment", "Exfoliating and soothing scalp care", 45, 1800, "🌿", 16),
            ("Hair and scalp spa", "Hair and scalp spa", "Ultimate relaxation and nourishment package", 60, 2800, "🌸", 17),
        ]

        service_objs = {}
        for cat, name, desc, dur, price, emoji, pos in services_data:
            srv = Service.objects.create(
                category=cat, name=name, description=desc, duration=dur, price=price, emoji=emoji, position=pos, active=True
            )
            service_objs[name] = srv

        # Stylists
        kevin = Stylist.objects.create(
            name="Kevin",
            role="Master Barber",
            bio="Master barber with over 10 years of experience crafting flawless fades and classic cuts.",
            emoji="👨‍🦰",
            off_days=""
        )
        barbering_services = [s for s in service_objs.values() if s.category == "Barbering"]
        kevin.services.set(barbering_services)

        brian = Stylist.objects.create(
            name="Brian",
            role="Barber",
            bio="Specialist in sharp beard styling and modern youth cuts.",
            emoji="🧔‍♂️",
            off_days="1" # Tuesday off
        )
        brian_serv_names = ["Classic cut", "Skin fade", "Kids cut", "Beard trim and shape"]
        brian.services.set([service_objs[n] for n in brian_serv_names])

        wanjiru = Stylist.objects.create(
            name="Wanjiru",
            role="Senior Stylist",
            bio="Expert in silk presses, vibrant colouring, and restorative hair treatments.",
            emoji="👩‍🦱",
            off_days="6" # Sunday off
        )
        wanjiru_services = [s for s in service_objs.values() if s.category in ["Hair styling", "Treatments"] or s.name == "Hair and scalp spa"]
        wanjiru.services.set(wanjiru_services)

        amina = Stylist.objects.create(
            name="Amina",
            role="Braids and Locs Specialist",
            bio="Master hands for intricate cornrows, box braids, and healthy loc maintenance.",
            emoji="👩🏾‍🦱",
            off_days="0" # Monday off
        )
        amina_services = [s for s in service_objs.values() if s.category in ["Braids and locs", "Treatments"] or s.name in ["Wash and blow-dry", "Hair and scalp spa"]]
        amina.services.set(amina_services)

        # Superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@crownandcomb.example', 'admin12345')

        # Demo appointments
        today = date.today()
        demo_appts_data = [
            ("ABC111", kevin, "John Doe", "0711000111", today, time(9, 0), [service_objs["Classic cut"]]),
            ("ABC222", kevin, "Mark Smith", "0711000222", today, time(10, 0), [service_objs["Skin fade"]]),
            ("ABC333", kevin, "David Lee", "0711000333", today, time(11, 0), [service_objs["Cut and beard combo"]]),
            ("ABC444", kevin, "Paul Vance", "0711000444", today, time(12, 0), [service_objs["Hot towel shave"]]),
            ("ABC555", brian, "Chris Pratt", "0711000555", today, time(9, 0), [service_objs["Classic cut"]]),
            ("ABC666", wanjiru, "Sarah Connor", "0711000666", today + timedelta(days=1), time(10, 0), [service_objs["Silk press"]]),
            ("ABC777", amina, "Grace Hopper", "0711000777", today + timedelta(days=1), time(11, 0), [service_objs["Box braids"]]),
            ("ABC888", wanjiru, "Diana Prince", "0711000888", today + timedelta(days=2), time(14, 0), [service_objs["Colour"]]),
            ("ABC999", kevin, "Bruce Wayne", "0711000999", today + timedelta(days=3), time(15, 0), [service_objs["Skin fade"], service_objs["Beard trim and shape"]]),
            ("ABCAAA", amina, "Selina Kyle", "0711000000", today + timedelta(days=4), time(10, 0), [service_objs["Loc retwist"]]),
        ]

        for code, st, cust_name, phone, appt_date, t_start, srv_list in demo_appts_data:
            dur = sum([s.duration for s in srv_list])
            price = sum([s.price for s in srv_list])
            appt = Appointment.objects.create(
                code=code,
                stylist=st,
                customer_name=cust_name,
                phone=phone,
                appt_date=appt_date,
                start_time=t_start,
                duration=dur,
                total_price=price,
                status="confirmed"
            )
            appt.services.set(srv_list)

        self.stdout.write(self.style.SUCCESS("Successfully seeded Crown & Comb demo data."))

import json
from datetime import datetime
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.mail import send_mail
from django.utils import timezone
from .models import SiteInfo, OpeningHour, Service, Stylist, Appointment
from .scheduling import get_availability, assign_stylist_for_slot, next_free, normalize_phone, phones_match, make_code, time_to_minutes, add_minutes

def get_or_create_site():
    s = SiteInfo.objects.first()
    if not s:
        s = SiteInfo.objects.create(
            name="Crown & Comb",
            tagline="Where every cut is a coronation",
            address="Nairobi, Kenya",
            phone="0700 000 000",
            email="hello@crownandcomb.example",
            currency="KSh",
            buffer_minutes=10
        )
    return s

@csrf_exempt
@require_http_methods(["GET"])
def site_view(request):
    s = get_or_create_site()
    hours_list = []
    days = range(7)
    for d in days:
        oh = OpeningHour.objects.filter(weekday=d).first()
        day_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        if oh:
            hours_list.append({
                "weekday": oh.weekday,
                "day": day_names[oh.weekday],
                "opens": oh.opens.strftime("%H:%M") if oh.opens and not oh.closed else "",
                "closes": oh.closes.strftime("%H:%M") if oh.closes and not oh.closed else "",
                "closed": oh.closed
            })
        else:
            hours_list.append({
                "weekday": d,
                "day": day_names[d],
                "opens": "",
                "closes": "",
                "closed": True
            })

    data = {
        "name": s.name,
        "tagline": s.tagline,
        "about": s.about,
        "address": s.address,
        "phone": s.phone,
        "email": s.email,
        "currency": s.currency,
        "hours": hours_list
    }
    return JsonResponse(data)

@csrf_exempt
@require_http_methods(["GET"])
def services_view(request):
    services = Service.objects.filter(active=True).order_by('position', 'id')
    cat_map = {}
    for serv in services:
        cname = serv.category
        if cname not in cat_map:
            cat_map[cname] = []
        cat_map[cname].append({
            "id": serv.id,
            "name": serv.name,
            "description": serv.description,
            "duration": serv.duration,
            "price": float(serv.price),
            "emoji": serv.emoji
        })

    categories = []
    for cname, s_list in cat_map.items():
        categories.append({
            "name": cname,
            "services": s_list
        })

    return JsonResponse({"categories": categories})

@csrf_exempt
@require_http_methods(["GET"])
def stylists_view(request):
    stylists = Stylist.objects.filter(active=True)
    out = []
    for st in stylists:
        s_ids = list(st.services.values_list('id', flat=True))
        off_list = [int(x.strip()) for x in st.off_days.split(",") if x.strip().isdigit()]
        out.append({
            "id": st.id,
            "name": st.name,
            "role": st.role,
            "bio": st.bio,
            "emoji": st.emoji,
            "service_ids": s_ids,
            "off_days": off_list
        })
    return JsonResponse(out, safe=False)

@csrf_exempt
@require_http_methods(["GET"])
def availability_view(request):
    date_str = request.GET.get("date", "")
    services_param = request.GET.get("services", "")
    stylist_param = request.GET.get("stylist", "any")

    s_ids = []
    for x in services_param.split(","):
        x = x.strip()
        if x.isdigit():
            s_ids.append(int(x))

    result, err = get_availability(date_str, s_ids, stylist_param)
    if err:
        return JsonResponse({"error": err}, status=400)
    return JsonResponse(result)

def serialize_appointment(appt):
    services_data = [{"id": s.id, "name": s.name} for s in appt.services.all()]
    t_start = appt.start_time
    t_end = add_minutes(t_start, appt.duration)
    return {
        "code": appt.code,
        "customer_name": appt.customer_name,
        "phone": appt.phone,
        "email": appt.email,
        "date": appt.appt_date.strftime("%Y-%m-%d"),
        "time": appt.start_time.strftime("%H:%M"),
        "end_time": t_end.strftime("%H:%M"),
        "duration": appt.duration,
        "total_price": float(appt.total_price),
        "stylist": {"id": appt.stylist.id, "name": appt.stylist.name},
        "services": services_data,
        "status": appt.status,
        "notes": appt.notes
    }

@csrf_exempt
@require_http_methods(["POST"])
def appointments_create_view(request):
    try:
        data = json.loads(request.body or "{}")
    except Exception:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    name = data.get("name", "").strip()
    phone = data.get("phone", "").strip()
    email = data.get("email", "").strip()
    date_str = data.get("date", "")
    time_str = data.get("time", "")
    services_raw = data.get("services", [])
    stylist_param = data.get("stylist", "any")
    notes = data.get("notes", "")

    if not name:
        return JsonResponse({"error": "Empty name"}, status=400)

    digits_phone = "".join([c for c in phone if c.isdigit()])
    if len(digits_phone) < 9:
        return JsonResponse({"error": "Phone must have at least 9 digits"}, status=400)

    if email and "@" not in email:
        return JsonResponse({"error": "Invalid email format"}, status=400)

    if not services_raw:
        return JsonResponse({"error": "No services selected"}, status=400)

    service_ids = [int(s) for s in services_raw]

    try:
        appt_date = datetime.strptime(date_str, "%Y-%m-%d").date()
    except Exception:
        return JsonResponse({"error": "Malformed date"}, status=400)

    stylist_obj, err = assign_stylist_for_slot(appt_date, time_str, service_ids, stylist_param)
    if err or not stylist_obj:
        return JsonResponse({"error": err or "That time is no longer available"}, status=400)

    services_objs = Service.objects.filter(id__in=service_ids)
    total_duration = sum([s.duration for s in services_objs])
    total_price = sum([s.price for s in services_objs])

    code = make_code()
    t_obj = datetime.strptime(time_str, "%H:%M").time()

    appt = Appointment.objects.create(
        code=code,
        stylist=stylist_obj,
        customer_name=name,
        phone=phone,
        email=email,
        appt_date=appt_date,
        start_time=t_obj,
        duration=total_duration,
        total_price=total_price,
        notes=notes,
        status="confirmed"
    )
    appt.services.set(services_objs)

    # Send console email
    try:
        send_mail(
            subject=f"Appointment Confirmed: {code}",
            message=f"Hi {name},\nYour appointment at Crown & Comb on {appt_date} at {time_str} with {stylist_obj.name} is confirmed. Code: {code}",
            from_email="hello@crownandcomb.example",
            recipient_list=[email] if email else ["admin@crownandcomb.example"],
            fail_silently=True
        )
    except Exception:
        pass

    return JsonResponse(serialize_appointment(appt), status=201)

@csrf_exempt
@require_http_methods(["GET"])
def appointment_detail_view(request, code):
    phone_param = request.GET.get("phone", "")
    appt = Appointment.objects.filter(code__iexact=code.strip()).first()
    if not appt or not phones_match(appt.phone, phone_param):
        return JsonResponse({"error": "Booking not found"}, status=404)

    return JsonResponse(serialize_appointment(appt))

@csrf_exempt
@require_http_methods(["POST"])
def appointment_cancel_view(request, code):
    try:
        data = json.loads(request.body or "{}")
    except Exception:
        data = {}

    phone_param = data.get("phone", "")
    appt = Appointment.objects.filter(code__iexact=code.strip()).first()
    if not appt or not phones_match(appt.phone, phone_param):
        return JsonResponse({"error": "Booking not found"}, status=404)

    if appt.status == "cancelled":
        return JsonResponse(serialize_appointment(appt))

    now_local = timezone.localtime(timezone.now())
    appt_dt = timezone.make_aware(datetime.combine(appt.appt_date, appt.start_time))
    diff_seconds = (appt_dt - now_local).total_seconds()

    if 0 <= diff_seconds < 7200: # under 2 hours
        return JsonResponse({"error": "Please call us to cancel within 2 hours of your appointment"}, status=400)

    appt.status = "cancelled"
    appt.save()

    return JsonResponse(serialize_appointment(appt))

@csrf_exempt
@require_http_methods(["GET"])
def next_free_view(request):
    res = next_free()
    return JsonResponse(res)

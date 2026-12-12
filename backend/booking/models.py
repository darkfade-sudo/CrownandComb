from django.db import models

class SiteInfo(models.Model):
    name = models.CharField(max_length=200, default="Crown & Comb")
    tagline = models.CharField(max_length=300, default="Where every cut is a coronation")
    about = models.TextField(blank=True)
    address = models.CharField(max_length=300, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    currency = models.CharField(max_length=10, default="KSh")
    buffer_minutes = models.IntegerField(default=10)

    def __str__(self):
        return self.name

class OpeningHour(models.Model):
    weekday = models.IntegerField(unique=True) # 0=Monday to 6=Sunday
    opens = models.TimeField(null=True, blank=True)
    closes = models.TimeField(null=True, blank=True)
    closed = models.BooleanField(default=False)

    def __str__(self):
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        if self.closed:
            return f"{days[self.weekday]}: Closed"
        return f"{days[self.weekday]}: {self.opens} - {self.closes}"

class Service(models.Model):
    category = models.CharField(max_length=100)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    duration = models.IntegerField(help_text="Duration in minutes")
    price = models.DecimalField(max_digits=10, decimal_places=2)
    emoji = models.CharField(max_length=20, default="✂️")
    position = models.IntegerField(default=0)
    active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.name} ({self.duration}m)"

class Stylist(models.Model):
    name = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    bio = models.TextField(blank=True)
    emoji = models.CharField(max_length=20, default="👤")
    off_days = models.CharField(max_length=100, blank=True, help_text="Comma-separated weekday numbers e.g. 1,6")
    services = models.ManyToManyField(Service, blank=True)
    active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Appointment(models.Model):
    code = models.CharField(max_length=10, unique=True)
    stylist = models.ForeignKey(Stylist, on_delete=models.CASCADE)
    customer_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=50)
    email = models.EmailField(blank=True)
    appt_date = models.DateField()
    start_time = models.TimeField()
    duration = models.IntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    services = models.ManyToManyField(Service)
    notes = models.TextField(blank=True)
    status = models.CharField(max_length=20, default="confirmed") # confirmed, cancelled, completed
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} - {self.customer_name} ({self.appt_date} {self.start_time})"

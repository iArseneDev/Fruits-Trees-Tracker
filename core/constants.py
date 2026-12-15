# core/constants.py

# --- roles ---
ROLE_ADMIN = "admin"
ROLE_MODERATOR = "moderator"
ROLE_USER = "user"
ROLE_CHOICES = [
    (ROLE_ADMIN, "Admin"),
    (ROLE_MODERATOR, "Moderator"),
    (ROLE_USER, "User"),
]

# --- normal user subtype ---
USER_TYPE_FARMER = "farmer"
USER_TYPE_HOME = "home"
USER_TYPE_CHOICES = [
    (USER_TYPE_FARMER, "Organisation / Farmer"),
    (USER_TYPE_HOME, "Home"),
]

# --- tree health ---
HEALTH_UNKNOWN = "unknown"
HEALTH_HEALTHY = "healthy"
HEALTH_SICK = "sick"
HEALTH_DEAD = "dead"
HEALTH_CHOICES = [
    (HEALTH_UNKNOWN, "Unknown"),
    (HEALTH_HEALTHY, "Healthy"),
    (HEALTH_SICK, "Sick"),
    (HEALTH_DEAD, "Dead"),
]

# --- harvest ranges ---
HARVEST_NONE = "none"
HARVEST_0_50 = "0-50"
HARVEST_50_100 = "50-100"
HARVEST_100_200 = "100-200"
HARVEST_200_500 = "200-500"
HARVEST_500_PLUS = "500+"
HARVEST_CHOICES = [
    (HARVEST_NONE, "Not yet harvesting"),
    (HARVEST_0_50, "0 – 50"),
    (HARVEST_50_100, "50 – 100"),
    (HARVEST_100_200, "100 – 200"),
    (HARVEST_200_500, "200 – 500"),
    (HARVEST_500_PLUS, "500+"),
]

# --- replacement request ---
REPL_PENDING = "pending"
REPL_APPROVED = "approved"
REPL_REJECTED = "rejected"
REPL_COMPLETED = "completed"
REPL_CHOICES = [
    (REPL_PENDING, "Pending"),
    (REPL_APPROVED, "Approved"),
    (REPL_REJECTED, "Rejected"),
    (REPL_COMPLETED, "Completed"),
]

# --- support request ---
REQ_OPEN = "open"
REQ_ANSWERED = "answered"
REQ_CLOSED = "closed"
REQ_CHOICES = [
    (REQ_OPEN, "Open"),
    (REQ_ANSWERED, "Answered"),
    (REQ_CLOSED, "Closed"),
]

# --- business rules ---
MIN_TREE_DISTANCE_METERS = 4

# --- map defaults (Rwanda center) ---
MAP_CENTER_LAT = -1.9441
MAP_CENTER_LNG = 30.0619
# Fruit Trees Tracker System

A Django-based platform for registering fruit trees, monitoring their
health and productivity, and viewing tree locations and analytics.

## Features

-   Public homepage with platform statistics and a public tree map.
-   User accounts for farmers, organisations, and households.
-   Tree registration with GPS coordinates and photo uploads.
-   Tree health monitoring by moderators and administrators.
-   Monitoring history, harvest estimates, and owner recommendations.
-   Replacement requests for dead trees.
-   Support requests between users and staff.
-   Dashboards and analytics for users and staff.
-   Role-based access control.

## User Roles

  -----------------------------------------------------------------------
  Role                                Main permissions
  ----------------------------------- -----------------------------------
  Admin                               Manage users and fruit species;
                                      access all staff features.

  Moderator                           View and record trees, monitor tree
                                      health, handle replacements, and
                                      answer support requests.

  User                                Register and manage own trees, view
                                      monitoring history and analytics,
                                      and submit support requests.
  -----------------------------------------------------------------------

User account types: - `farmer` --- farmers or organisations managing
multiple trees. - `home` --- households managing a small number of
trees.

## Technology Stack

-   Backend: Django (Python 3.12)
-   Database: SQLite for development
-   Frontend: Django templates, HTML, CSS, and vanilla JavaScript
-   Image processing: Pillow
-   Authentication: Django authentication with a custom `accounts.User`
    model

## Project Structure

``` text
fruittracker/
├── config/          # Django project configuration
├── core/            # Shared constants and utilities
├── accounts/        # Authentication, profiles, and user management
├── trees/           # Fruit species, trees, and tree APIs
├── monitoring/      # Health observations and replacements
├── requests_app/    # User support requests
├── analytics/       # Dashboards and analytics
├── api_ai/          # Placeholder AI endpoints
├── public/          # Public pages and map
├── templates/       # Centralized Django templates
│   ├── public/
│   ├── user/
│   └── manage/
├── static/          # CSS and JavaScript assets
├── media/           # Uploaded images
├── manage.py
└── requirements.txt
```

All templates are centralized in `templates/`. URL names are flat (not
namespaced), and each app defines its own URL paths.

## Quick Start

### 1. Clone the repository

``` bash
git clone <repo-url> fruittracker
cd fruittracker
```

### 2. Create and activate a virtual environment

``` bash
python -m venv venv
source venv/bin/activate
```

On Windows:

``` powershell
venv\Scripts\activate
```

### 3. Install dependencies

``` bash
pip install -r requirements.txt
```

### 4. Apply database migrations

``` bash
python manage.py migrate
```

### 5. Create an administrator

``` bash
python manage.py createsuperuser
```

After creating the account, set its `role` to `admin` through the Django
admin interface if required.

### 6. Start the development server

``` bash
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in your browser.

## Important Business Rules

-   Trees must be at least **4 metres apart**. The distance rule is
    checked in both the browser and backend.
-   Dead trees are excluded from the distance check so replacements can
    use the same location.
-   A monitoring record updates the tree's current health status.
-   Only dead trees can be replaced.
-   A tree should not receive another replacement request while it has a
    pending or approved request.
-   After login, administrators and moderators are directed to
    `/m/dashboard/`; normal users are directed to `/u/dashboard/`.

## Main URLs

  URL                Purpose                    Access
  ------------------ -------------------------- -----------------------------
  `/`                Public homepage            Public
  `/map/`            Public tree map            Public
  `/login/`          Sign in                    Public
  `/signup/`         Create a user account      Public
  `/u/dashboard/`    User dashboard             User
  `/u/trees/`        User's trees               User
  `/u/analytics/`    User analytics             User
  `/m/dashboard/`    Staff dashboard            Admin, moderator
  `/m/trees/`        Manage trees               Admin, moderator
  `/m/monitoring/`   Record tree observations   Admin, moderator
  `/m/species/`      Manage fruit species       Staff; adding is admin-only
  `/m/users/`        Manage users               Admin

## Main API Endpoints

  ------------------------------------------------------------------------------
  Method and endpoint            Purpose                 Access
  ------------------------------ ----------------------- -----------------------
  `GET /api/species/`            List fruit species      Public

  `GET /api/check-distance/`     Check the 4-metre       Public
                                 planting rule           

  `GET /api/public/trees/`       Retrieve trees for the  Public
                                 public map              

  `GET /api/public/analytics/`   Retrieve public         Public
                                 location analytics      

  `GET /api/tree/<pk>/`          Retrieve tree details   Public

  `GET /api/nearby-trees/`       Find nearby trees       Staff

  `POST /api/monitoring/add/`    Save a monitoring       Staff
                                 observation             
  ------------------------------------------------------------------------------

Staff API requests require authentication and the appropriate role. AJAX
POST requests must include a CSRF token.

## Development Commands

``` bash
# Run the development server
python manage.py runserver

# Check the Django project
python manage.py check

# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Open the Django shell
python manage.py shell

# Create an administrator account
python manage.py createsuperuser
```

## Development Notes

-   Backend changes should keep view context keys aligned with the
    template contracts documented by the project.
-   Frontend templates should use the existing context variables and
    should not create views, models, or URL routes.
-   Run `python manage.py check` after making changes.
-   Keep this README updated when setup instructions, routes, or major
    features change.

## Roadmap

-   Complete the remaining frontend templates.
-   Implement the public map and its filters.
-   Complete the moderator GPS monitoring interface.
-   Finish the replacement workflow interface.
-   Add demo-data seeding.
-   Integrate the planned AI health and harvest prediction features.
-   Add CSV exports and email notifications.

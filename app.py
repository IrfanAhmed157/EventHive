from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
import os
from flask import render_template, request, redirect, url_for, flash


app = Flask(__name__)
app.secret_key = "eventhive_secret_key"

# ✅ Ensure database exists
DB_NAME = "eventhive.db"


def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.cursor()

        # Create users table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT NOT NULL,
            password TEXT NOT NULL
        )
        """)

        # Create admin table
        cur.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
        """)

        # Insert default admin if not exists
        cur.execute("SELECT * FROM admins WHERE email = ?", ("admin@test.com",))
        if not cur.fetchone():
            cur.execute("INSERT INTO admins (email, password) VALUES (?, ?)", ("admin@test.com", "admin123"))

        conn.commit()


# Initialize database at start
init_db()

# -------------------- ROUTES ----------------------

@app.route('/')
@app.route('/welcome')
def welcome():
    return render_template('welcome.html')


@app.route('/choice')
def choice():
    return render_template('choice.html')


@app.route('/user-choose')
def user_choose():
    return render_template('user_choose.html')


# -------------------- USER REGISTRATION ----------------------

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash("Passwords do not match!", "error")
            return redirect(url_for('register'))

        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE email = ?", (email,))
            if cur.fetchone():
                flash("Email already registered!", "error")
                return redirect(url_for('register'))
            cur.execute("INSERT INTO users (name, email, phone, password) VALUES (?, ?, ?, ?)",
                        (name, email, phone, password))
            conn.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for('user_login'))

    return render_template('register.html')


# -------------------- USER LOGIN ----------------------

@app.route('/user-login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, password))
            user = cur.fetchone()

        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            flash("Login successful!", "success")
            return redirect(url_for('user_home'))
        else:
            flash("Invalid email or password!", "error")
            return redirect(url_for('user_login'))

    return render_template('user_login.html')


# -------------------- USER HOME ----------------------

@app.route('/user-home')
def user_home():
    if 'user_id' not in session:
        flash("Please login first!", "error")
        return redirect(url_for('user_login'))
    return render_template('user_home.html')


# -------------------- USER LOGOUT ----------------------

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('choice'))


# -------------------- ADMIN LOGIN ----------------------

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    return render_template('login_admin.html')


@app.route('/login-admin', methods=['GET', 'POST'])
def login_admin():
    if request.method == 'POST':
        email = request.form['email'].strip()
        password = request.form['password'].strip()

        conn = sqlite3.connect("eventhive.db")
        cur = conn.cursor()
        cur.execute("SELECT * FROM admins WHERE email = ? AND password = ?", (email, password))
        admin = cur.fetchone()
        conn.close()

        if admin:
            session['admin'] = email
            # ✅ Return page with JavaScript alert + redirect
            return '''
                <script>
                    alert("✅ Admin login successful!");
                    window.location.href = "/admin-home";
                </script>
            '''
        else:
            return '''
                <script>
                    alert("❌ Invalid admin email or password!");
                    window.location.href = "/login-admin";
                </script>
            '''

    return render_template('login_admin.html')

# -------------------- ADMIN HOME ----------------------

@app.route('/admin-home')
def admin_home():
    if 'admin' not in session:
        return '''
            <script>
                alert("⚠️ Please login as admin first!");
                window.location.href = "/login-admin";
            </script>
        '''
    return render_template('admin_home.html')

# ✅ Admin Dashboard Route
@app.route('/admin-dashboard')
def admin_dashboard():
    return render_template('dashboard_admin.html')


# =========================
# 🔹 ADMIN EVENT MANAGEMENT
# =========================
@app.route("/admin-event-management")
def admin_event_management():
    return render_template("event_management.html")

# -------------------- ADMIN LOGOUT ----------------------

# =========================
# 🔹 ADMIN PARTICIPATION MANAGEMENT
# =========================
@app.route("/admin-participation")
def admin_participation():
    return render_template("participate_management.html")

# =========================
# 🔹 ADMIN TEAM MANAGEMENT
# =========================
@app.route("/admin-team")
def admin_team():
    return render_template("team_admin.html")

# =========================
# 🔹 ADMIN REVIEWS & FEEDBACK
# =========================
@app.route("/admin-feedback")
def admin_feedback():
    return render_template("review_admin.html")


# -------------------- Admin: View All Registered Users --------------------
# -------------------- Admin: View All Registered Users --------------------
@app.route('/admin/user-info')
def admin_user_info():
    import sqlite3
    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    # ✅ Create 'users' table automatically if it doesn't exist
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            name TEXT,
            email TEXT UNIQUE,
            phone TEXT,
            registered_on TEXT DEFAULT CURRENT_TIMESTAMP,
            last_login TEXT
        )
    ''')

    # ✅ Fetch user details safely (will return empty list if no data)
    cur.execute('SELECT name, email, phone, registered_on, last_login FROM users')
    users = cur.fetchall()
    conn.close()

    # ✅ Render the template — works even if table is empty
    return render_template('admin_user_info.html', users=users)



@app.route('/logout-admin')
def logout_admin():
    session.pop('admin', None)
    return '''
        <script>
            alert("👋 Admin logged out successfully!");
            window.location.href = "/login-admin";
        </script>
    '''


# -------------------- OTHER USER PAGES ----------------------

@app.route('/organize')
def organize():
    if 'user_id' not in session:
        return redirect(url_for('user_login'))
    return render_template('organize.html')


@app.route('/school')
def school():
    return render_template('school.html')


@app.route('/alumni-school')
def alumni_school():
    return render_template('alumni_school.html')

@app.route('/annual-school')
def annual_school():
    return render_template('annual_school.html')

@app.route('/farewell-school')
def farewell_school():
    return render_template('farewell_school.html')

@app.route('/religous-school')
def religous_school():
    return render_template('religous_school.html')

@app.route('/book-school')
def book_school():
    return render_template('book_school.html')

@app.route('/yoga-school')
def yoga_school():
    return render_template('yoga_school.html')

@app.route('/sports-school')
def sports_school():
    return render_template('sports_school.html')

@app.route('/talents-school')
def talents_school():
    return render_template('talents_school.html')

@app.route('/art-school')
def art_school():
    return render_template('art_school.html')


@app.route('/college')
def college():
    return render_template('college.html')

@app.route('/hackathon-clg')
def hackathon_clg():
    return render_template('hackathon_clg.html')

@app.route('/cultural-clg')
def cultural_clg():
    return render_template('cultural_clg.html')

@app.route('/talents-clg')
def talents_clg():
    return render_template('talents_clg.html')

@app.route('/filmn-clg')
def film_clg():
    return render_template('film_clg.html')

@app.route('/religous-clg')
def religous_clg():
    return render_template('religous_clg.html')

@app.route('/yoga-clg')
def yoga_clg():
    return render_template('yoga_clg.html')

@app.route('/sports-clg')
def sports_clg():
    return render_template('sports_clg.html')


@app.route('/society')
def society():
    return render_template('society.html')

@app.route('/cultural-society')
def cultural_society():
    return render_template('cultural_society.html')


@app.route('/food-society')
def food_society():
    return render_template('food_society.html')


@app.route('/religious-society')
def religious_society():
    return render_template('religious_society.html')

@app.route('/fitness-society')
def fitness_society():
    return render_template('fitness_society.html')


@app.route('/movie-society')
def movie_society():
    return render_template('movie_society.html')

@app.route('/house')
def house():
    return render_template('house.html')

@app.route('/cocktail-house')
def cocktail_house():
    return render_template('cocktail_house.html')


@app.route('/housewarming-house')
def housewarming_house():
    return render_template('housewarming_house.html')


@app.route('/themed-house')
def themed_house():
    return render_template('themed_house.html')


@app.route('/religious-house')
def religious_house():
    return render_template('religious_house.html')


@app.route('/birthday-house')
def birthday_house():
    return render_template('birthday_house.html')


@app.route('/anniversary-house')
def anniversary_house():
    return render_template('anniversary_house.html')

@app.route('/hotel')
def hotels():
    return render_template('hotel.html')

@app.route('/conference-hotel')
def conference_hotel():
    return render_template('conference_hotel.html')


@app.route('/anniversary-hotel')
def anniversary_hotel():
    return render_template('anniversary_hotel.html')


@app.route('/engagement-hotel')
def engagement_hotel():
    return render_template('engagement_hotel.html')


@app.route('/birthday-hotel')
def birthday_hotel():
    return render_template('birthday_hotel.html')


@app.route('/reunion-hotel')
def reunion_hotel():
    return render_template('reunion_hotel.html')


@app.route('/theme-hotel')
def theme_hotel():
    return render_template('theme_hotel.html')

@app.route('/office')
def office():
    return render_template('office.html')

@app.route('/annual-office')
def annual_office():
    return render_template('annual_office.html')


@app.route('/award-office')
def award_office():
    return render_template('award_office.html')


@app.route('/farewell-office')
def farewell_office():
    return render_template('farewell_office.html')


@app.route('/company-office')
def company_office():
    return render_template('company_office.html')


@app.route('/launch-office')
def launch_office():
    return render_template('launch_office.html')


@app.route('/theme-office')
def theme_office():
    return render_template('theme_office.html')

@app.route('/resorts')
def resorts():
    return render_template('resorts.html')

@app.route('/reception-resort')
def reception_resort():
    return render_template('reception_resort.html')


@app.route('/concert-resort')
def concert_resort():
    return render_template('concert_resort.html')


@app.route('/birthday-resort')
def birthday_resort():
    return render_template('birthday_resort.html')


@app.route('/anniversary-resort')
def anniversary_resort():
    return render_template('anniversary_resort.html')


@app.route('/farewell-resort')
def farewell_resort():
    return render_template('farewell_resort.html')


@app.route('/theme-resort')
def theme_resort():
    return render_template('theme_resort.html')

@app.route('/open-ground')
def open_ground():
    return render_template('open_grounds.html')

@app.route('/concert-ground')
def concert_ground():
    return render_template('concert_ground.html')


@app.route('/cultural-ground')
def cultural_ground():
    return render_template('cultural_ground.html')


@app.route('/theatre-ground')
def theatre_ground():
    return render_template('theatre_ground.html')


@app.route('/sports-ground')
def sports_ground():
    return render_template('sports_ground.html')


@app.route('/fair-ground')
def fairs_ground():
    return render_template('fairs_open.ground')


@app.route('/food-ground')
def food_ground():
    return render_template('food_ground.html')

@app.route('/hall')
def event_hall():
    return render_template('event_hall.html')

@app.route('/wedding-hall')
def wedding_hall():
    return render_template('wedding_hall.html')


@app.route('/reception-hall')
def reception_hall():
    return render_template('reception_hall.html')


@app.route('/engagement-hall')
def engagement_hall():
    return render_template('engagement_hall.html')


@app.route('/baby-hall')
def baby_hall():
    return render_template('baby_hall.html')


@app.route('/birthday-hall')
def birthday_hall():
    return render_template('birthday_hall.html')


@app.route('/anniversary-hall')
def anniversary_hall():
    return render_template('anniversary_hall.html')


@app.route('/award-hall')
def award_hall():
    return render_template('award_hall.html')


@app.route('/exhibition-hall')
def exhibition_hall():
    return render_template('exhibition_hall.html')

@app.route('/participate')
def participate():
    if 'user_id' not in session:
        return redirect(url_for('user_login'))
    return render_template('participate.html')


@app.route('/my-events')
def my_events():
    return render_template('my_event.html')


@app.route('/work')
def work():
    return render_template('work.html')


@app.route('/review')
def reviews():
    return render_template('review.html')


@app.route('/about')
def about():
    return render_template('about.html')



# -------------------- RUN APP ----------------------

if __name__ == '__main__':
    app.run(debug=True)


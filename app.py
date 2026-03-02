from flask import Flask, render_template, request, jsonify, redirect, url_for, session, flash
from flask_mysqldb import MySQL
import os
from datetime import datetime
from dotenv import load_dotenv
load_dotenv()
app = Flask(__name__)

app.secret_key = os.getenv('SECRET_KEY')


# MySQL Configuration using environment variables
app.config['MYSQL_HOST'] = os.environ.get('MYSQL_HOST')
app.config['MYSQL_USER'] = os.environ.get('MYSQL_USER')
app.config['MYSQL_PASSWORD'] = os.environ.get('MYSQL_PASSWORD')
app.config['MYSQL_DB'] = os.environ.get('MYSQL_DB')
for k in ['MYSQL_HOST','MYSQL_USER','MYSQL_PASSWORD','MYSQL_DB']:
    if not app.config.get(k):
        raise RuntimeError(f"Missing required env var: {k}")
mysql = MySQL(app)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/handle_booking', methods=['POST'])
def handle_booking():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        car_name = request.form['car_name']
        message = request.form['message']
        
        try:
            cur = mysql.connection.cursor()
            cur.execute("""
                INSERT INTO bookings (name, email, phone, car_name, service_details, status)
                VALUES (%s, %s, %s, %s, %s, 'pending')
            """, (name, email, phone, car_name, message))
            mysql.connection.commit()
            booking_id = cur.lastrowid
            cur.close()
            
            return jsonify({'success': True, 'message': 'Your booking has been submitted successfully!'})
        except Exception as e:
            print(f"Error: {e}")
            return jsonify({'success': False, 'message': 'An error occurred while processing your booking.'})

# Admin routes
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        # Use environment variables for admin credentials
        admin_username = os.environ.get('ADMIN_USERNAME')
        admin_password = os.environ.get('ADMIN_PASSWORD')
        
        if username == admin_username and password == admin_password:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials', 'danger')
    
    return render_template('admin_login.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM bookings ORDER BY booking_date DESC")
    bookings = cur.fetchall()
    cur.close()
    
    return render_template('admin_dashboard.html', bookings=bookings)

@app.route('/admin/update_status/<int:booking_id>', methods=['POST'])
def update_status(booking_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    
    new_status = request.form['status']
    
    try:
        cur = mysql.connection.cursor()
        
        # First get the booking details
        cur.execute("SELECT name, email, phone, car_name, service_details FROM bookings WHERE id = %s", (booking_id,))
        booking = cur.fetchone()
        
        if booking:
            # Update the status
            cur.execute("UPDATE bookings SET status = %s WHERE id = %s", (new_status, booking_id))
            mysql.connection.commit()
            
        cur.close()
        flash('Status updated successfully', 'success')
    except Exception as e:
        flash('Error updating status', 'danger')
        print(f"Error: {e}")
    
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))

@app.route('/check-booking', methods=['GET', 'POST'])
def check_booking():
    if request.method == 'POST':
        email = request.form['email']
        phone = request.form['phone']
        
        cur = mysql.connection.cursor()
        cur.execute("""
            SELECT id, name, car_name, service_details, booking_date, status 
            FROM bookings 
            WHERE email = %s AND phone = %s
            ORDER BY booking_date DESC
        """, (email, phone))
        bookings = cur.fetchall()
        cur.close()
        
        if not bookings:
            flash('No bookings found with that email and phone number', 'info')
            return redirect(url_for('check_booking'))
        
        return render_template('booking_status.html', bookings=bookings)
    
    return render_template('check_booking.html')

@app.route('/booking-details/<int:booking_id>')
def booking_details(booking_id):
    # Verify the booking belongs to the user (optional security measure)
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT id, name, email, phone, car_name, service_details, booking_date, status 
        FROM bookings 
        WHERE id = %s
    """, (booking_id,))
    booking = cur.fetchone()
    cur.close()
    
    if not booking:
        flash('Booking not found', 'danger')
        return redirect(url_for('check_booking'))
    
    return render_template('booking_details.html', booking=booking)

@app.route('/admin/delete_booking/<int:booking_id>', methods=['POST'])
def delete_booking(booking_id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM bookings WHERE id = %s", (booking_id,))
        mysql.connection.commit()
        cur.close()
        flash('Booking deleted successfully', 'success')
    except Exception as e:
        flash('Error deleting booking', 'danger')
        print(f"Error: {e}")

    return redirect(url_for('admin_dashboard'))

@app.route('/cancel_booking/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    try:
        cur = mysql.connection.cursor()
        
        # Update status
        cur.execute("UPDATE bookings SET status = %s WHERE id = %s", ('cancelled', booking_id))
        mysql.connection.commit()
        
        cur.close()
        flash("Your booking has been cancelled.", "success")
    except Exception as e:
        flash("Error cancelling booking.", "danger")
        print(f"Error: {e}")

    return redirect(url_for('check_booking', booking_id=booking_id))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
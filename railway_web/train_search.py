import mysql.connector
from mysql.connector import Error
from tkinter import *
from tkinter import messagebox
from datetime import date

# Connect to MySQL database
def connect_to_db():
    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="root",
            database="railwaydb"
        )
        return conn
    except Error as e:
        messagebox.showerror("Database Connection Error", str(e))
        return None

# Get station_id based on station name
def get_station_id(station_name):
    conn = connect_to_db()
    if conn:
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT station_id FROM stations WHERE station_name = %s", (station_name,))
            result = cursor.fetchone()
            if result:
                return result[0]
            else:
                messagebox.showinfo("Error", f"Station '{station_name}' not found.")
                return None
        except Error as e:
            messagebox.showerror("Error", f"Failed to get station ID: {e}")
        finally:
            cursor.close()
            conn.close()

# Show available trains based on source and destination
def show_available_trains():
    source = source_entry.get()
    destination = destination_entry.get()

    if source == "" or destination == "":
        messagebox.showwarning("Input Error", "Source and Destination are required.")
        return

    source_id = get_station_id(source)
    destination_id = get_station_id(destination)

    if source_id and destination_id:
        conn = connect_to_db()
        if conn:
            cursor = conn.cursor(dictionary=True)
            try:
                cursor.execute("""
                    SELECT train_id, train_name, source_station_id, destination_station_id
                    FROM trains
                    WHERE source_station_id = %s AND destination_station_id = %s
                """, (source_id, destination_id))
                results = cursor.fetchall()

                if results:
                    available_trains = ""
                    for row in results:
                        available_trains += f"Train ID: {row['train_id']} - {row['train_name']}\n"
                    messagebox.showinfo("Available Trains", available_trains)
                else:
                    messagebox.showinfo("No Trains", "No trains available for this route.")
            except Error as e:
                messagebox.showerror("Error", f"Failed to fetch trains: {e}")
            finally:
                cursor.close()
                conn.close()

# Add a new booking
def add_booking():
    name = name_entry.get()
    phone = phone_entry.get()
    train_id = train_id_entry.get()

    if name == "" or phone == "" or train_id == "":
        messagebox.showwarning("Input Error", "Name, Phone, and Train ID are required.")
        return

    conn = connect_to_db()
    if conn:
        cursor = conn.cursor()
        
        try:
            # Insert passenger
            cursor.execute("INSERT INTO passengers (name, phone, age, gender, email) VALUES (%s, %s, NULL, 'Other', NULL)", (name, phone))
            passenger_id = cursor.lastrowid
            messagebox.showinfo("DEBUG", f"Passenger ID: {passenger_id}")

            # Insert booking
            today = date.today()
            cursor.execute("""
                INSERT INTO bookings (passenger_id, train_id, booking_date, journey_date, status)
                VALUES (%s, %s, %s, %s, 'Booked')
            """, (passenger_id, train_id, today, today))

            conn.commit()
            messagebox.showinfo("Success", f"Ticket booked successfully!\nYour Passenger ID: {passenger_id}")
        except Error as e:
            messagebox.showerror("Error", f"Failed to add booking: {e}")
        finally:
            cursor.close()
            conn.close()

# Search for bookings by name and phone
def search_booking():
    name = name_entry.get()
    phone = phone_entry.get()

    if name == "" or phone == "":
        messagebox.showwarning("Input Error", "Name and Phone number are required to search.")
        return

    conn = connect_to_db()
    if conn:
        cursor = conn.cursor(dictionary=True)
        try:
            cursor.execute("""
                SELECT b.booking_id, p.passenger_id, p.name, p.phone, b.train_id, b.journey_date, b.status
                FROM bookings b
                JOIN passengers p ON b.passenger_id = p.passenger_id
                WHERE p.name = %s AND p.phone = %s
            """, (name, phone))
            results = cursor.fetchall()
            if results:
                bookings_info = ""
                for row in results:
                    bookings_info += (
                        f"Booking ID: {row['booking_id']}\n"
                        f"Passenger ID: {row['passenger_id']}\n"
                        f"Train ID: {row['train_id']}\n"
                        f"Journey Date: {row['journey_date']}\n"
                        f"Status: {row['status']}\n\n"
                    )
                messagebox.showinfo("Booking Found", bookings_info)
            else:
                messagebox.showinfo("No Booking", "No bookings found for this passenger.")
        except Error as e:
            messagebox.showerror("Error", f"Failed to search booking: {e}")
        finally:
            cursor.close()
            conn.close()

# Cancel a booking
def cancel_booking():
    booking_id = booking_id_entry.get()

    if booking_id == "":
        messagebox.showwarning("Input Error", "Booking ID is required to cancel.")
        return

    conn = connect_to_db()
    if conn:
        cursor = conn.cursor(dictionary=True)  # Ensure the cursor returns results as a dictionary
        
        try:
            # Check if booking exists and get current status
            cursor.execute("SELECT status FROM bookings WHERE booking_id = %s", (booking_id,))
            result = cursor.fetchone()

            if result:
                if result['status'] == 'Booked':  # Now you can access status as a dictionary key
                    cursor.execute("UPDATE bookings SET status = 'Cancelled' WHERE booking_id = %s", (booking_id,))
                    conn.commit()
                    messagebox.showinfo("Success", "Booking cancelled successfully.")
                else:
                    messagebox.showinfo("Error", "Booking is already cancelled.")
            else:
                messagebox.showinfo("Error", "Booking ID not found.")
        except Error as e:
            messagebox.showerror("Error", f"Failed to cancel booking: {e}")
        finally:
            cursor.close()
            conn.close()


# GUI setup
window = Tk()
window.title("Train Reservation System")
window.geometry("500x500")
window.configure(bg="#f0f0f0")


# Source and Destination
Label(window, text="Source Station:", bg="#f0f0f0").pack()
source_entry = Entry(window, width=30)
source_entry.pack()

Label(window, text="Destination Station:", bg="#f0f0f0").pack()
destination_entry = Entry(window, width=30)
destination_entry.pack()

Button(window, text="Show Available Trains", command=show_available_trains, bg="#28a745", fg="white", width=20).pack(pady=10)

# Name and Phone
Label(window, text="Name:", bg="#f0f0f0").pack()
name_entry = Entry(window, width=30)
name_entry.pack()

Label(window, text="Phone:", bg="#f0f0f0").pack()
phone_entry = Entry(window, width=30)
phone_entry.pack()

Label(window, text="Train ID:", bg="#f0f0f0").pack()
train_id_entry = Entry(window, width=30)
train_id_entry.pack()

Button(window, text="Book Ticket", command=add_booking, bg="#28a745", fg="white", width=20).pack(pady=10)

# Search and Cancel Booking
Label(window, text="Booking ID to cancel:", bg="#f0f0f0").pack()
booking_id_entry = Entry(window, width=30)
booking_id_entry.pack()

Button(window, text="Search Booking", command=search_booking, bg="#007bff", fg="white", width=20).pack(pady=10)
Button(window, text="Cancel Booking", command=cancel_booking, bg="#dc3545", fg="white", width=20).pack()

window.mainloop()

# Impor pustaka yang dibutuhkan, termasuk 'request' untuk mendapatkan session ID
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit

# Inisialisasi aplikasi Flask
app = Flask(__name__)
app.config['SECRET_KEY'] = 'kunci-rahasia-yang-sangat-aman!'

# Inisialisasi SocketIO untuk komunikasi real-time
socketio = SocketIO(app)

# Dictionary untuk menyimpan pengguna yang sedang online
# Key: session ID (request.sid), Value: username
online_users = {}

# Route utama untuk menampilkan halaman chat
@app.route('/')
def index():
    # Menampilkan file index.html dari folder templates
    return render_template('index.html')

# Handler saat pengguna baru bergabung dengan namanya
@socketio.on('user_join')
def handle_user_join(data):
    username = data['user']
    # Menyimpan username yang terhubung dengan session ID unik mereka
    online_users[request.sid] = username
    print(f"Pengguna '{username}' telah bergabung.")
    # Mengirim pesan status ke SEMUA klien
    emit('status', {'msg': f"'{username}' telah bergabung dalam obrolan."}, broadcast=True)

# Handler saat pengguna mengirim pesan chat
@socketio.on('message')
def handle_message(data):
    print(f"Pesan diterima dari '{data['user']}': {data['text']}")
    # Mengirim kembali pesan ke SEMUA klien
    emit('message', data, broadcast=True)

# Handler saat ada pengguna yang sedang mengetik
@socketio.on('typing')
def handle_typing(data):
    # Mengirim event 'typing' ke semua klien KECUALI pengirimnya
    emit('typing', data, broadcast=True, include_self=False)

# Handler saat koneksi pengguna terputus (misalnya, menutup tab browser)
@socketio.on('disconnect')
def handle_disconnect():
    # Mengambil nama pengguna dan menghapusnya dari dictionary
    username = online_users.pop(request.sid, 'Seseorang')
    print(f"Pengguna '{username}' telah keluar.")
    # Mengirim pesan status bahwa pengguna telah keluar ke SEMUA klien
    emit('status', {'msg': f"'{username}' telah keluar dari obrolan."}, broadcast=True)

# Menjalankan server saat skrip dieksekusi
if __name__ == '__main__':
    print("Server chat dimulai di http://localhost:5000")
    # Menjalankan aplikasi dengan SocketIO pada port 5000
    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
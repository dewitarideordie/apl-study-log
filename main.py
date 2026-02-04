catatan = []
target_harian = 0  # Target belajar dalam menit
waktu_countdown_berjalan = 0  # Durasi countdown yang sudah diselesaikan hari ini (menit)

# Import library yang diperlukan
import time
import sys
import threading
import os

# Untuk menangkap input non-blocking di Linux/Unix
if sys.platform != 'win32':
    import termios
    import tty

# Warna ANSI untuk terminal
class Warna:
    HEADER = '\033[95m'
    CYAN = '\033[96m'
    HIJAU = '\033[92m'
    KUNING = '\033[93m'
    MERAH = '\033[91m'
    RESET = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

def tampilkan_header(judul):
    """Menampilkan header dengan gaya menarik"""
    print(f"\n{Warna.BOLD}{Warna.CYAN}{'='*60}{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.CYAN}{judul.center(60)}{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.CYAN}{'='*60}{Warna.RESET}")

def buat_progress_bar(tercapai, target, panjang=30):
    """Membuat progress bar visual"""
    persentase = (tercapai / target * 100) if target > 0 else 0
    filled = int(panjang * tercapai / target) if target > 0 else 0
    bar = '█' * filled + '░' * (panjang - filled)
    return f"[{Warna.HIJAU}{bar}{Warna.RESET}] {persentase:.1f}%"


def menu_pause():
    """Menu ketika countdown di-pause"""
    print(f"\n\n{Warna.BOLD}{Warna.KUNING}{'='*60}{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.KUNING}⏸️  COUNTDOWN DIJEDA{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.KUNING}{'='*60}{Warna.RESET}")
    print(f"{Warna.KUNING}1. Lanjutkan countdown{Warna.RESET}")
    print(f"{Warna.MERAH}2. Batalkan sesi belajar{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.KUNING}{'='*60}{Warna.RESET}\n")
    
    while True:
        try:
            pilihan = input(f"{Warna.KUNING}Pilih opsi (1-2){Warna.RESET}: ").strip()
            
            if pilihan == "1":
                return True  # Lanjutkan
            elif pilihan == "2":
                return False  # Batalkan
            else:
                print(f"{Warna.MERAH}❌ Pilihan tidak valid, silakan pilih 1 atau 2{Warna.RESET}")
        except KeyboardInterrupt:
            print(f"\n{Warna.MERAH}❌ Input dibatalkan{Warna.RESET}")
            return False
        except Exception as e:
            print(f"{Warna.MERAH}❌ Error: {str(e)}{Warna.RESET}")
            return False


def get_input_with_timeout(prompt, timeout=1):
    """Menangkap input dengan timeout menggunakan thread"""
    input_buffer = []
    
    def input_thread():
        try:
            line = sys.stdin.readline()
            if line:
                input_buffer.append(line.strip().lower())
        except:
            pass
    
    # Tampilkan prompt tanpa newline
    print(prompt, end='', flush=True)
    
    # Buat thread untuk menangkap input
    thread = threading.Thread(target=input_thread, daemon=True)
    thread.start()
    thread.join(timeout=timeout)
    
    if input_buffer:
        return input_buffer[0]
    return None


def get_char_non_blocking():
    """Tangkap satu karakter tanpa blocking (Linux/Windows)."""
    if sys.platform == 'win32':
        try:
            import msvcrt
            if msvcrt.kbhit():
                return msvcrt.getch().decode('utf-8').lower()
        except:
            return None
    else:
        try:
            import select
            fd = sys.stdin.fileno()
            if select.select([sys.stdin], [], [], 0)[0]:
                old_settings = termios.tcgetattr(fd)
                try:
                    tty.setraw(fd)
                    ch = sys.stdin.read(1)
                    return ch.lower()
                finally:
                    termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        except:
            return None
    return None

def tambah_catatan():
    tampilkan_header("📚 Tambah Catatan Belajar")
    
    # Meminta input dari user
    mapel = input(f"{Warna.KUNING}Masukkan nama mapel{Warna.RESET}: ")
    topik = input(f"{Warna.KUNING}Masukkan topik{Warna.RESET}: ")
    durasi = input(f"{Warna.KUNING}Masukkan durasi belajar (menit){Warna.RESET}: ")
    notes = input(f"{Warna.KUNING}Tambahkan catatan (opsional, tekan Enter jika tidak ada){Warna.RESET}: ")
    
    # Validasi input durasi
    try:
        durasi = int(durasi)
        if durasi <= 0:
            print(f"{Warna.MERAH}❌ Durasi harus lebih dari 0 menit!{Warna.RESET}")
            return
    except ValueError:
        print(f"{Warna.MERAH}❌ Durasi harus berupa angka!{Warna.RESET}")
        return
    
    # Membuat catatan dalam bentuk dictionary (mudah dipahami)
    catatan_baru = {
        "mapel": mapel,
        "topik": topik,
        "durasi": durasi,
        "notes": notes if notes else "-"
    }
    
    # Menyimpan ke dalam list
    catatan.append(catatan_baru)
    print(f"{Warna.HIJAU}✓ Catatan '{mapel}' berhasil disimpan!{Warna.RESET}")

def lihat_catatan():
    tampilkan_header("📖 Daftar Catatan Belajar")
    
    if len(catatan) == 0:
        print(f"{Warna.KUNING}Oops! Kamu belum mencatat apapun...{Warna.RESET}\n")
        return
    
    # Header tabel dengan warna
    header = f"{Warna.BOLD}{Warna.CYAN}┌────┬────────────────┬──────────────────────┬────────────────┐{Warna.RESET}"
    print(header)
    print(f"{Warna.BOLD}{Warna.CYAN}│ No │ Mapel          │ Topik                │ Durasi (menit) │{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.CYAN}├────┼────────────────┼──────────────────────┼────────────────┤{Warna.RESET}")
    
    for i, note in enumerate(catatan, 1):
        mapel = note['mapel'][:14].ljust(14)
        topik = note['topik'][:20].ljust(20)
        durasi = str(note['durasi']).rjust(14)
        print(f"{Warna.CYAN}│ {i:2d} │ {mapel} │ {topik} │ {durasi} │{Warna.RESET}")
    
    print(f"{Warna.BOLD}{Warna.CYAN}└────┴────────────────┴──────────────────────┴────────────────┘{Warna.RESET}")
    
    # Tampilkan detail catatan lengkap
    print(f"\n{Warna.BOLD}{Warna.KUNING}Lihat detail catatan? (y/n){Warna.RESET}: ", end="")
    pilih = input().lower()
    
    if pilih == 'y':
        print(f"\n{Warna.CYAN}{'─'*60}{Warna.RESET}")
        for i, note in enumerate(catatan, 1):
            print(f"\n{Warna.BOLD}Catatan #{i}{Warna.RESET}")
            print(f"  {Warna.HIJAU}Mapel{Warna.RESET}  : {note['mapel']}")
            print(f"  {Warna.HIJAU}Topik{Warna.RESET}   : {note['topik']}")
            print(f"  {Warna.HIJAU}Durasi{Warna.RESET}  : {note['durasi']} menit")
            print(f"  {Warna.HIJAU}Catatan{Warna.RESET} : {note['notes']}")
            print(f"{Warna.CYAN}{'─'*60}{Warna.RESET}")
    print()


def total_waktu():
    tampilkan_header("⏱️  Total Waktu Belajar")
    
    if len(catatan) == 0:
        print(f"{Warna.KUNING}Belum ada catatan belajar.{Warna.RESET}\n")
        return
    
    total = sum(note['durasi'] for note in catatan)
    jam = total // 60
    menit = total % 60
    
    print(f"{Warna.BOLD}{Warna.CYAN}┌─────────────────────────────────┐{Warna.RESET}")
    print(f"{Warna.CYAN}│ Total Waktu Belajar              │{Warna.RESET}")
    print(f"{Warna.CYAN}├─────────────────────────────────┤{Warna.RESET}")
    print(f"{Warna.CYAN}│ {total:3d} menit                    │{Warna.RESET}")
    print(f"{Warna.CYAN}│ {jam} jam {menit:2d} menit                │{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.HIJAU}└─────────────────────────────────┘{Warna.RESET}\n")


def set_target_harian():
    global target_harian
    tampilkan_header("🎯 Set Target Harian")
    
    try:
        target = int(input(f"{Warna.KUNING}Berapa target belajar hari ini? (menit){Warna.RESET}: "))
        if target <= 0:
            print(f"{Warna.MERAH}❌ Target harus lebih dari 0 menit!{Warna.RESET}")
            return
        target_harian = target
        print(f"{Warna.HIJAU}✓ Target harian diatur ke {target} menit{Warna.RESET}\n")
    except ValueError:
        print(f"{Warna.MERAH}❌ Target harus berupa angka!{Warna.RESET}")


def cek_progress_harian():
    tampilkan_header("📊 Progress Harian")
    
    if target_harian == 0:
        print(f"{Warna.KUNING}⚠️  Belum ada target harian. Silakan set target terlebih dahulu!{Warna.RESET}\n")
        return
    
    # Hitung total waktu belajar dari catatan + waktu countdown
    total_catatan = sum(note['durasi'] for note in catatan) if len(catatan) > 0 else 0
    total_tercapai = waktu_countdown_berjalan
    kurang = target_harian - waktu_countdown_berjalan
    
    print(f"{Warna.BOLD}{Warna.CYAN}┌──────────────────────────────────────────┐{Warna.RESET}")
    print(f"{Warna.CYAN}│ Target: {str(target_harian)+' menit':.<31} │{Warna.RESET}")
    print(f"{Warna.CYAN}│ Dari Catatan: {str(total_catatan)+' menit':.<24} │{Warna.RESET}")
    print(f"{Warna.CYAN}│ Dari Countdown: {str(waktu_countdown_berjalan)+' menit':.<22} │{Warna.RESET}")
    print(f"{Warna.CYAN}│ Total Tercapai: {str(total_tercapai)+' menit':.<22} │{Warna.RESET}")
    
    # Tentukan status target
    if kurang > 0:
        print(f"{Warna.CYAN}├──────────────────────────────────────────┤{Warna.RESET}")
        print(f"{Warna.KUNING}│ ⏳ Status: Belum Tercapai               │{Warna.RESET}")
        print(f"{Warna.KUNING}│ Kurang: {str(kurang)+' menit':.<31} │{Warna.RESET}")
    else:
        print(f"{Warna.CYAN}├──────────────────────────────────────────┤{Warna.RESET}")
        print(f"{Warna.HIJAU}│ ✓ Status: TARGET TERCAPAI! 🎉          │{Warna.RESET}")
        print(f"{Warna.HIJAU}│ Lebih: {str(-kurang)+' menit':.<32} │{Warna.RESET}")
    
    print(f"{Warna.CYAN}│ Progress:                                │{Warna.RESET}")
    print(f"{Warna.CYAN}│ {buat_progress_bar(total_tercapai, target_harian):<38} │{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.CYAN}└──────────────────────────────────────────┘{Warna.RESET}\n")


def mulai_sesi_belajar():
    """Fungsi untuk memulai sesi belajar dengan countdown dan fitur pause"""
    global waktu_countdown_berjalan
    
    tampilkan_header("⏰ Mulai Sesi Belajar")
    
    if len(catatan) == 0:
        print(f"{Warna.MERAH}❌ Belum ada catatan belajar. Silakan tambah catatan terlebih dahulu!{Warna.RESET}\n")
        return
    
    # Tampilkan daftar mapel
    print(f"\n{Warna.BOLD}{Warna.HIJAU}Pilih mapel yang ingin dipelajari:{Warna.RESET}")
    for i, note in enumerate(catatan, 1):
        print(f"  {i}. {note['mapel']} - {note['topik']} ({note['durasi']} menit)")
    
    try:
        pilih = int(input(f"\n{Warna.KUNING}Pilih nomor mapel (1-{len(catatan)}){Warna.RESET}: "))
        if pilih < 1 or pilih > len(catatan):
            print(f"{Warna.MERAH}❌ Pilihan tidak valid!{Warna.RESET}")
            return
        
        note_terpilih = catatan[pilih - 1]
        durasi_menit = note_terpilih['durasi']
        durasi_detik = durasi_menit * 60
        
        # Tampilkan info sesi
        print(f"\n{Warna.HIJAU}{'='*60}{Warna.RESET}")
        print(f"{Warna.BOLD}{Warna.HIJAU}🎯 SESI BELAJAR DIMULAI{Warna.RESET}")
        print(f"{Warna.HIJAU}{'='*60}{Warna.RESET}")
        print(f"{Warna.CYAN}Mapel : {note_terpilih['mapel']}{Warna.RESET}")
        print(f"{Warna.CYAN}Topik  : {note_terpilih['topik']}{Warna.RESET}")
        print(f"{Warna.CYAN}Catatan: {note_terpilih['notes']}{Warna.RESET}")
        print(f"{Warna.CYAN}Durasi : {durasi_menit} menit{Warna.RESET}")
        print(f"{Warna.HIJAU}{'='*60}{Warna.RESET}\n")
        
        # Countdown
        mulai = input(f"{Warna.KUNING}Tekan Enter untuk memulai countdown...{Warna.RESET}")
        print(f"\n{Warna.BOLD}{Warna.MERAH}COUNTDOWN DIMULAI!{Warna.RESET}")
        print(f"{Warna.BOLD}{Warna.KUNING}(Tekan 'p' atau spasi untuk pause){Warna.RESET}\n")
        
        time.sleep(1)
        
        # Countdown visual
        sisa_detik = durasi_detik
        countdown_berhasil = True
        
        try:
            while sisa_detik > 0:
                menit = sisa_detik // 60
                detik = sisa_detik % 60
                
                # Progress bar
                progress = buat_progress_bar(durasi_detik - sisa_detik, durasi_detik)
                
                # Tampilkan countdown
                print(f"\r{Warna.BOLD}{Warna.KUNING}⏱️  {menit:02d}:{detik:02d} {Warna.RESET} {progress}", end="", flush=True)
                
                # Tunggu 1 detik sambil mendeteksi input satu karakter non-blocking
                ch = get_char_non_blocking()
                time.sleep(1)

                if ch is not None and ch in ('p', ' '):
                    # Restore terminal mode before calling blocking input
                    if sys.platform != 'win32':
                        try:
                            os.system('stty sane')
                        except:
                            pass

                    # Tampilkan menu pause
                    lanjutkan = menu_pause()

                    if lanjutkan:
                        print(f"{Warna.BOLD}{Warna.MERAH}COUNTDOWN DILANJUTKAN!{Warna.RESET}")
                        print(f"{Warna.BOLD}{Warna.KUNING}(Tekan 'p' atau spasi untuk pause){Warna.RESET}\n")
                    else:
                        print(f"{Warna.KUNING}⚠️  Sesi belajar dibatalkan.{Warna.RESET}")
                        time.sleep(1)
                        print(f"{Warna.KUNING}Kembali ke menu utama...{Warna.RESET}\n")
                        time.sleep(1)
                        countdown_berhasil = False
                        break
                
                sisa_detik -= 1
        
        except KeyboardInterrupt:
            print(f"\n\n{Warna.KUNING}⚠️  Countdown dibatalkan (Ctrl+C).{Warna.RESET}")
            time.sleep(1)
            print(f"{Warna.KUNING}Kembali ke menu utama...{Warna.RESET}\n")
            time.sleep(1)
            countdown_berhasil = False
        
        # Jika countdown berhasil, tambahkan ke total waktu belajar
        if countdown_berhasil:
            waktu_countdown_berjalan += durasi_menit
            
            # Selesai
            print(f"\n\n{Warna.BOLD}{Warna.HIJAU}{'='*60}{Warna.RESET}")
            print(f"{Warna.BOLD}{Warna.HIJAU}✓ SESI SELESAI! BAGUS SEKALI! 🎉{Warna.RESET}")
            print(f"{Warna.HIJAU}Waktu belajar hari ini: +{durasi_menit} menit{Warna.RESET}")
            print(f"{Warna.HIJAU}{'='*60}{Warna.RESET}")
            time.sleep(2)
            print(f"\n{Warna.KUNING}Kembali ke menu utama...{Warna.RESET}\n")
            time.sleep(1)
        
    except ValueError:
        print(f"{Warna.MERAH}❌ Input harus berupa angka!{Warna.RESET}")


def menu():
    print(f"\n{Warna.BOLD}{Warna.HEADER}╔══════════════════════════════════╗{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.HEADER}║       📚 STUDY LOG APP 📚        ║{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.HEADER}╠══════════════════════════════════╣{Warna.RESET}")
    print(f"{Warna.HEADER}║ 1. 📝 Tambah catatan belajar     ║{Warna.RESET}")
    print(f"{Warna.HEADER}║ 2. 📖 Lihat catatan belajar      ║{Warna.RESET}")
    print(f"{Warna.HEADER}║ 3. ⏱️  Total waktu belajar        ║{Warna.RESET}")
    print(f"{Warna.HEADER}║ 4. 🎯 Set target harian          ║{Warna.RESET}")
    print(f"{Warna.HEADER}║ 5. 📊 Cek progress harian        ║{Warna.RESET}")
    print(f"{Warna.HEADER}║ 6. ⏰ Mulai sesi belajar          ║{Warna.RESET}")
    print(f"{Warna.HEADER}║ 7. 🚪 Keluar                     ║{Warna.RESET}")
    print(f"{Warna.BOLD}{Warna.HEADER}╚══════════════════════════════════╝{Warna.RESET}")

while True:
    menu()
    pilihan = input(f"{Warna.BOLD}{Warna.KUNING}Pilih menu (1-7){Warna.RESET}: ")

    if pilihan == "1":
        tambah_catatan()
    elif pilihan == "2":
        lihat_catatan()
    elif pilihan == "3":
        total_waktu()
    elif pilihan == "4":
        set_target_harian()
    elif pilihan == "5":
        cek_progress_harian()
    elif pilihan == "6":
        mulai_sesi_belajar()
    elif pilihan == "7":
        print(f"\n{Warna.HIJAU}{Warna.BOLD}Terima kasih! Terus semangat belajar! 💪{Warna.RESET}\n")
        break
    else:
        print(f"{Warna.MERAH}❌ Pilihan tidak valid. Silakan pilih 1-7.{Warna.RESET}")
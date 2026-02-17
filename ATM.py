import json
from typing import Dict
from datetime import datetime
from colorama import init, Fore
from getpass import getpass

init(autoreset=True) # Mengaktifkan colorama supaya teks di terminal bisa berwarna dan otomatis kembali normal setelah dicetak.


def format_rupiah(angka: int) -> str:
    return f"Rp.{angka:,}".replace(",", ".")


def input_rupiah(pesan: str) -> int:
    while True:
        user_input = input(pesan)

        bersih = user_input.lower().replace("rp", "")
        bersih = bersih.replace(".", "").replace(",", "").strip()

        if bersih.isdigit():
            return int(bersih)

        print(Fore.RED + "❌ Masukkan nominal yang valid! Contoh: Rp.100.000")


def atm_box(title: str):
    print(Fore.CYAN + "\n" + "=" * 50)
    print(Fore.YELLOW + title.center(50))
    print(Fore.CYAN + "=" * 50)


class User:
    def __init__(self, nama: str, pin: str):
        self.nama = nama
        self._pin = pin

    def cek_pin(self, pin_input: str) -> bool:
        return self._pin == pin_input

    def set_pin(self, pin_baru: str):
        self._pin = pin_baru


class Santri(User):
    def __init__(self, nama: str, nis: str, saldo_awal: int, pin: str):
        super().__init__(nama, pin)
        self.nis = nis
        self.__saldo = saldo_awal
        self.riwayat = []

    @property
    def saldo(self) -> int: 
        return self.__saldo

    def setor(self, jumlah: int):
        self.__saldo += jumlah
        waktu = datetime.now().strftime("%d-%m-%Y %H:%M")
        self.riwayat.append(f"[{waktu}] Setor + {format_rupiah(jumlah)}")

    def tarik(self, jumlah: int) -> bool:
        if jumlah > self.__saldo:
            return False
        self.__saldo -= jumlah
        waktu = datetime.now().strftime("%d-%m-%Y %H:%M")
        self.riwayat.append(f"[{waktu}] Tarik - {format_rupiah(jumlah)}")
        return True


    def transfer(self, tujuan: "Santri", jumlah: int) -> bool:
        if jumlah > self.__saldo:
            return False
        self.__saldo -= jumlah
        tujuan._Santri__saldo += jumlah
        waktu = datetime.now().strftime("%d-%m-%Y %H:%M")
        self.riwayat.append(f"[{waktu}] Transfer ke {tujuan.nama} - {format_rupiah(jumlah)}")
        tujuan.riwayat.append(f"[{waktu}] Transfer dari {self.nama} + {format_rupiah(jumlah)}")
        return True


    def to_dict(self) -> Dict:
        return {
            "nama": self.nama,
            "nis": self.nis,
            "saldo": self.__saldo,
            "riwayat": self.riwayat
        }


class Admin(User):
    def __init__(self, file_path: str = "admin.json"):
        self.file_path = file_path
        self.username = ""
        self.failed_attempts = 0
        self.is_locked = False
        super().__init__("Administrator", "1234")
        self.load_admin()

    def load_admin(self):
        try:
            with open(self.file_path, "r") as file:
                data = json.load(file)
                self.nama = data["nama"]
                self.username = data["username"]
                self._pin = data["pin"]  # langsung simpan PIN
                self.failed_attempts = data["failed_attempts"]
                self.is_locked = data["is_locked"]
        except FileNotFoundError:
            self.username = "admin"
            self.save_admin()

    def save_admin(self):
        data = {
            "nama": self.nama,
            "username": self.username,
            "pin": self._pin,  # simpan PIN biasa
            "failed_attempts": self.failed_attempts,
            "is_locked": self.is_locked
        }
        with open(self.file_path, "w") as file:
            json.dump(data, file)

    def cek_login(self, username: str, pin: str) -> bool:
        if self.is_locked:
            return False

        if username == self.username and self.cek_pin(pin):
            self.failed_attempts = 0
            self.save_admin()
            self.log("Login berhasil")
            return True

        self.failed_attempts += 1
        if self.failed_attempts >= 3:
            self.is_locked = True
            self.log("Akun terkunci karena 3x salah PIN")

        self.save_admin()
        return False

    def ganti_pin(self, pin_lama: str, pin_baru: str) -> bool:
        if self.cek_pin(pin_lama):
            self.set_pin(pin_baru)
            self.save_admin()
            self.log("Ganti PIN admin")
            return True
        return False

    def hapus_akun(self, data_santri: Dict[str, Santri], nis: str) -> bool:
        if nis in data_santri:
            del data_santri[nis]
            self.log(f"Hapus akun NIS {nis}")
            return True
        return False

    def log(self, pesan: str):
        waktu = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open("admin_log.txt", "a") as file:
            file.write(f"[{waktu}] {pesan}\n")



class BankSystem:
    def __init__(self):
        self.data_santri: Dict[str, Santri] = {}
        self.load_data()
        self.admin = Admin()

    def simpan_data(self):
        data = {nis: santri.to_dict() for nis, santri in self.data_santri.items()}
        with open("tabungan.json", "w") as file:
            json.dump(data, file)

    def load_data(self):
        try:
            with open("tabungan.json", "r") as file:
                data = json.load(file)
                for nis, info in data.items():
                    santri = Santri(info["nama"], nis, info["saldo"], "1234")
                    santri.riwayat = info["riwayat"]
                    self.data_santri[nis] = santri
        except:
            pass

    def menu(self):
        while True:
            atm_box("TABUNGAN DIGITAL SANTRI")
            print("1. Daftar Rekening")
            print("2. Login Santri")
            print("3. Login Admin")
            print("4. Keluar")

            pilih = input("Pilih menu: ")

            if pilih == "1":
                self.buka_rekening()
            elif pilih == "2":
                self.login_santri()
            elif pilih == "3":
                self.login_admin()
            elif pilih == "4":
                break

    def buka_rekening(self):
        atm_box("BUKA REKENING BARU")
        nama = input("Masukkan Nama: ")
        nis = input("Masukkan NIS: ")

        if nis in self.data_santri:
            print(Fore.RED + "❌ NIS sudah terdaftar!")
            return

        saldo_awal = input_rupiah("Saldo Awal (Rp.): ")
        pin = getpass("Buat PIN: ")

        santri = Santri(nama, nis, saldo_awal, pin)
        self.data_santri[nis] = santri
        self.simpan_data()
        print(Fore.GREEN + f"\n🎉 Selamat {nama}, rekening berhasil dibuat!")

    def login_santri(self):
        atm_box("LOGIN SANTRI")
        nis = input("Masukkan NIS: ")
        pin = input("Masukkan PIN: ")

        santri = self.data_santri.get(nis)

        if not santri or not santri.cek_pin(pin):
            print(Fore.RED + "❌ Login gagal!")
            return

        print(Fore.GREEN + f"\n🎉 Selamat datang {santri.nama}, berhasil login!")

        while True:
            atm_box(f"MENU {santri.nama}")
            print("1. Cek Saldo")
            print("2. Setor dana")
            print("3. Tarik dana")
            print("4. Transfer dana")
            print("5. Riwayat transaksi")
            print("6. Logout")

            pilih = input("Pilih: ")

            if pilih == "1":
                print(Fore.GREEN + "\n💰 Saldo:", format_rupiah(santri.saldo))

            elif pilih == "2":
                jumlah = input_rupiah("Masukkan Jumlah Setor (Rp.): ")
                santri.setor(jumlah)
                self.simpan_data()
                print(Fore.GREEN + "✅ Berhasil setor!")

            elif pilih == "3":
                jumlah = input_rupiah("Masukkan Jumlah Tarik (Rp.): ")
                if santri.tarik(jumlah):
                    self.simpan_data()
                    print(Fore.GREEN + "✅ Berhasil tarik!")
                else:
                    print(Fore.RED + "❌ Saldo tidak cukup!")

            elif pilih == "4":
                nis_tujuan = input("Masukkan NIS Tujuan: ")
                tujuan = self.data_santri.get(nis_tujuan)

                if not tujuan:
                    print(Fore.RED + "❌ NIS tujuan tidak ditemukan!")
                    continue

                jumlah = input_rupiah("Masukkan Jumlah Transfer (Rp.): ")

                if santri.transfer(tujuan, jumlah):
                    self.simpan_data()
                    print(Fore.GREEN + "✅ Transfer berhasil!")
                else:
                    print(Fore.RED + "❌ Saldo tidak cukup!")

            elif pilih == "5":
                print("\n=== Riwayat Transaksi ===")
                if not santri.riwayat:
                    print("⚠️  Belum ada transaksi.")
                else:
                    for r in santri.riwayat:
                        print(r)

            elif pilih == "6":
                print(Fore.GREEN + "\n🎉 Logout berhasil! Jazakumullahu khairan telah menggunakan ATM santri")
                break

    def login_admin(self):
        atm_box("LOGIN ADMIN")

        username = input("Username: ")
        pin = getpass("PIN: ")

        if not self.admin.cek_login(username, pin):
            if self.admin.is_locked:
                print(Fore.RED + "🚫 Akun terkunci karena 3x salah PIN!")
            else:
                print(Fore.RED + "❌ Login gagal!")
            return

        print(Fore.GREEN + f"\n🎉 Selamat datang {self.admin.nama}, berhasil login!")

        while True:
            atm_box("MENU ADMIN")
            print("1. Lihat Semua Santri")
            print("2. Hapus Akun")
            print("3. Ganti PIN")
            print("4. Logout")

            pilih = input("Pilih: ")

            if pilih == "1":
                if not self.data_santri:
                    print("⚠️ Tidak ada data santri.")
                else:
                    for nis, s in self.data_santri.items():
                        print("\n=== Data Santri ===")
                        print(f"\n{nis} | {s.nama} | {format_rupiah(s.saldo)}")

            elif pilih == "2":
                nis = input("Masukkan NIS yang ingin dihapus: ")
                if self.admin.hapus_akun(self.data_santri, nis):
                    self.simpan_data()
                    print(Fore.GREEN + "✅ Akun berhasil dihapus!")
                else:
                    print(Fore.RED + "❌ NIS tidak ditemukan!")

            elif pilih == "3":
                pin_lama = getpass("PIN lama: ")
                pin_baru = getpass("PIN baru: ")
                if self.admin.ganti_pin(pin_lama, pin_baru):
                    print(Fore.GREEN + "✅ PIN berhasil diganti!")
                else:
                    print(Fore.RED + "❌ PIN lama salah!")

            elif pilih == "4":
                self.admin.log("Logout admin")
                break


if __name__ == "__main__":
    sistem = BankSystem()
    sistem.menu()

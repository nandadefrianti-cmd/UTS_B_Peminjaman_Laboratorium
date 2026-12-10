# =====================================================
# PROYEK UTS BAGIAN B
# SISTEM PEMINJAMAN PERANGKAT LABORATORIUM
# Python 3.13
# Nama : Nanda Deprianti
# =====================================================


# -----------------------------------------------------
# 1. CLASS PERANGKAT DAN ARRAY KATALOG
# -----------------------------------------------------

class Perangkat:
    def __init__(self, kode, nama, stok):
        self.kode = kode
        self.nama = nama
        self.stok = stok


class Katalog:
    def __init__(self):
        self.kapasitas = 5
        self.data = [None] * self.kapasitas

        # Data awal perangkat
        self.data[0] = Perangkat("P12", "Proyektor", 3)
        self.data[1] = Perangkat("P25", "Kabel HDMI", 2)
        self.data[2] = Perangkat("P31", "Mouse", 1)
        self.data[3] = Perangkat("P46", "Adaptor", 4)

    def cari(self, kode):
        for perangkat in self.data:
            if perangkat is not None:
                if perangkat.kode == kode:
                    return perangkat
        return None

    def tambah(self, kode, nama, stok):
        if self.cari(kode) is not None:
            print("Kode perangkat sudah digunakan!")
            return False

        for i in range(self.kapasitas):
            if self.data[i] is None:
                self.data[i] = Perangkat(kode, nama, stok)
                print("Perangkat berhasil ditambahkan!")
                return True

        print("Katalog sudah penuh!")
        return False

    def tampilkan(self):
        print("\n========== DAFTAR PERANGKAT ==========")
        print(f"{'Kode':<10}{'Nama':<20}{'Stok':<10}")

        for perangkat in self.data:
            if perangkat is not None:
                print(
                    f"{perangkat.kode:<10}"
                    f"{perangkat.nama:<20}"
                    f"{perangkat.stok:<10}"
                )


# -----------------------------------------------------
# 2. CLASS REQUEST PEMINJAMAN
# -----------------------------------------------------

class Permintaan:
    def __init__(self, nim, kode, jumlah):
        self.nim = nim
        self.kode = kode
        self.jumlah = jumlah


# -----------------------------------------------------
# 3. STACK UNTUK FITUR UNDO
# -----------------------------------------------------

class StackUndo:
    def __init__(self):
        self.data = []

    def push(self, jumlah_lama):
        self.data.append(jumlah_lama)

    def pop(self):
        if len(self.data) == 0:
            return None

        return self.data.pop()

    def kosong(self):
        return len(self.data) == 0

    def clear(self):
        self.data.clear()


# -----------------------------------------------------
# 4. CIRCULAR QUEUE UNTUK ANTREAN FIFO
# -----------------------------------------------------

class CircularQueue:
    def __init__(self, kapasitas=5):
        self.kapasitas = kapasitas
        self.data = [None] * kapasitas
        self.front = 0
        self.size = 0

    def enqueue(self, permintaan):
        if self.size == self.kapasitas:
            print("Antrean penuh! Permintaan belum dikirim.")
            return False

        next_index = (self.front + self.size) % self.kapasitas
        self.data[next_index] = permintaan
        self.size += 1

        print("Permintaan berhasil masuk antrean!")
        return True

    def dequeue(self):
        if self.size == 0:
            return None

        permintaan = self.data[self.front]
        self.data[self.front] = None

        self.front = (self.front + 1) % self.kapasitas
        self.size -= 1

        return permintaan

    def tampilkan(self):
        print("\n========== ANTREAN PEMINJAMAN ==========")

        if self.size == 0:
            print("Antrean masih kosong.")
            return

        for i in range(self.size):
            index = (self.front + i) % self.kapasitas
            p = self.data[index]

            print(
                f"{i + 1}. NIM: {p.nim} | "
                f"Kode: {p.kode} | Jumlah: {p.jumlah}"
            )


# -----------------------------------------------------
# 5. SINGLY LINKED LIST UNTUK RIWAYAT
# -----------------------------------------------------

class Node:
    def __init__(self, nim, kode, jumlah, berhasil, sisa_stok):
        self.nim = nim
        self.kode = kode
        self.jumlah = jumlah
        self.berhasil = berhasil
        self.sisa_stok = sisa_stok
        self.next = None


class Riwayat:
    def __init__(self):
        self.head = None
        self.tail = None

    def tambah(self, nim, kode, jumlah, berhasil, sisa_stok):
        node_baru = Node(
            nim, kode, jumlah, berhasil, sisa_stok
        )

        if self.head is None:
            self.head = node_baru
            self.tail = node_baru
        else:
            self.tail.next = node_baru
            self.tail = node_baru

    def tampilkan(self):
        print("\n========== RIWAYAT PELAYANAN ==========")

        if self.head is None:
            print("Belum ada riwayat pelayanan.")
            return

        print(
            f"{'NIM':<12}{'Kode':<10}"
            f"{'Jumlah':<10}{'Hasil':<12}{'Sisa Stok':<10}"
        )

        current = self.head

        while current is not None:
            hasil = "Berhasil" if current.berhasil else "Ditolak"

            print(
                f"{current.nim:<12}"
                f"{current.kode:<10}"
                f"{current.jumlah:<10}"
                f"{hasil:<12}"
                f"{current.sisa_stok:<10}"
            )

            current = current.next


# -----------------------------------------------------
# 6. SISTEM UTAMA
# -----------------------------------------------------

katalog = Katalog()
antrean = CircularQueue(5)
riwayat = Riwayat()
undo_stack = StackUndo()

formulir = None


# -----------------------------------------------------
# 7. MEMBUAT FORMULIR PEMINJAMAN
# -----------------------------------------------------

def buat_permintaan():
    global formulir

    nim = input("Masukkan NIM: ").strip()
    kode = input("Masukkan kode perangkat: ").strip().upper()

    if nim == "":
        print("NIM tidak boleh kosong!")
        return

    if katalog.cari(kode) is None:
        print("Kode perangkat tidak ditemukan!")
        return

    try:
        jumlah = int(input("Masukkan jumlah peminjaman: "))

        if jumlah <= 0:
            print("Jumlah harus berupa bilangan bulat positif!")
            return

    except ValueError:
        print("Jumlah harus berupa bilangan bulat!")
        return

    formulir = Permintaan(nim, kode, jumlah)
    undo_stack.clear()

    print("Formulir peminjaman berhasil dibuat!")


# -----------------------------------------------------
# 8. MENGUBAH JUMLAH PEMINJAMAN
# -----------------------------------------------------

def ubah_jumlah():
    if formulir is None:
        print("Belum ada formulir peminjaman!")
        return

    try:
        jumlah_baru = int(input("Masukkan jumlah baru: "))

        if jumlah_baru <= 0:
            print("Jumlah harus positif!")
            return

    except ValueError:
        print("Masukkan bilangan bulat yang valid!")
        return

    undo_stack.push(formulir.jumlah)
    formulir.jumlah = jumlah_baru

    print("Jumlah berhasil diubah menjadi", jumlah_baru)


# -----------------------------------------------------
# 9. UNDO PERUBAHAN
# -----------------------------------------------------

def undo_perubahan():
    if formulir is None:
        print("Tidak ada formulir yang aktif!")
        return

    jumlah_lama = undo_stack.pop()

    if jumlah_lama is None:
        print("Tidak ada perubahan untuk di-Undo!")
        return

    formulir.jumlah = jumlah_lama

    print("Undo berhasil!")
    print("Jumlah sekarang:", formulir.jumlah)


# -----------------------------------------------------
# 10. MENGIRIM PERMINTAAN KE ANTREAN
# -----------------------------------------------------

def kirim_permintaan():
    global formulir

    if formulir is None:
        print("Belum ada formulir peminjaman!")
        return

    berhasil = antrean.enqueue(formulir)

    if berhasil:
        formulir = None
        undo_stack.clear()


# -----------------------------------------------------
# 11. MELAYANI ANTREAN
# -----------------------------------------------------

def layani_permintaan():
    permintaan = antrean.dequeue()

    if permintaan is None:
        print("Antrean kosong! Tidak ada permintaan dilayani.")
        return

    perangkat = katalog.cari(permintaan.kode)

    if perangkat.stok >= permintaan.jumlah:
        perangkat.stok -= permintaan.jumlah
        berhasil = True

        print("\nPeminjaman berhasil dilayani!")

    else:
        berhasil = False

        print("\nPeminjaman ditolak karena stok tidak mencukupi!")

    riwayat.tambah(
        permintaan.nim,
        permintaan.kode,
        permintaan.jumlah,
        berhasil,
        perangkat.stok
    )

    print("NIM:", permintaan.nim)
    print("Kode:", permintaan.kode)
    print("Sisa stok:", perangkat.stok)


# -----------------------------------------------------
# 12. MENU PROGRAM
# -----------------------------------------------------

def menu():
    while True:
        print("\n==========================================")
        print(" SISTEM PEMINJAMAN PERANGKAT LABORATORIUM")
        print("==========================================")
        print("1. Tampilkan daftar perangkat")
        print("2. Buat permintaan peminjaman")
        print("3. Ubah jumlah peminjaman")
        print("4. Undo perubahan jumlah")
        print("5. Kirim permintaan ke antrean")
        print("6. Layani antrean")
        print("7. Tampilkan antrean")
        print("8. Tampilkan riwayat pelayanan")
        print("9. Tambah perangkat")
        print("10. Keluar")

        pilihan = input("Pilih menu (1-10): ").strip()

        if pilihan == "1":
            katalog.tampilkan()

        elif pilihan == "2":
            buat_permintaan()

        elif pilihan == "3":
            ubah_jumlah()

        elif pilihan == "4":
            undo_perubahan()

        elif pilihan == "5":
            kirim_permintaan()

        elif pilihan == "6":
            layani_permintaan()

        elif pilihan == "7":
            antrean.tampilkan()

        elif pilihan == "8":
            riwayat.tampilkan()

        elif pilihan == "9":
            kode = input("Kode perangkat: ").strip().upper()
            nama = input("Nama perangkat: ").strip()

            try:
                stok = int(input("Stok awal: "))

                if stok < 0 or nama == "" or kode == "":
                    print("Data perangkat tidak valid!")
                else:
                    katalog.tambah(kode, nama, stok)

            except ValueError:
                print("Stok harus berupa bilangan bulat!")

        elif pilihan == "10":
            print("Terima kasih telah menggunakan program!")
            break

        else:
            print("Pilihan tidak valid! Silakan coba lagi.")


# -----------------------------------------------------
# MENJALANKAN PROGRAM
# -----------------------------------------------------

if __name__ == "__main__":
    menu()

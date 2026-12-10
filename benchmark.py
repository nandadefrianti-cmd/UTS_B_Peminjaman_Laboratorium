import time
import statistics
import io
from contextlib import redirect_stdout
from main import CircularQueue

def benchmark_pop(n):
    hasil_waktu = []

    for _ in range(3):
        data = list(range(n))
        hasil = []

        mulai = time.perf_counter()

        while data:
            hasil.append(data.pop(0))

        selesai = time.perf_counter()

        hasil_waktu.append(selesai - mulai)

        # Memastikan urutan data benar
        assert hasil == list(range(n))

    return statistics.median(hasil_waktu)


def benchmark_circular(n):
    hasil_waktu = []

    for _ in range(3):
        antrean = CircularQueue(n)

        # Persiapan data tidak dihitung dalam waktu benchmark
        with redirect_stdout(io.StringIO()):
            for i in range(n):
                antrean.enqueue(i)

        hasil = []

        mulai = time.perf_counter()

        while antrean.size > 0:
            hasil.append(antrean.dequeue())

        selesai = time.perf_counter()

        hasil_waktu.append(selesai - mulai)

        # Memastikan urutan data benar
        assert hasil == list(range(n))

    return statistics.median(hasil_waktu)


print("\n===== BENCHMARK ANTREAN =====")
print("Pengulangan: 3 kali")
print("Hasil waktu menggunakan median\n")

print(f"{'Jumlah Data':<15}{'pop(0) (ms)':<20}{'Circular Queue (ms)':<20}")

for n in [100, 1000, 10000]:
    waktu_pop = benchmark_pop(n) * 1000
    waktu_circular = benchmark_circular(n) * 1000

    print(
        f"{n:<15}"
        f"{waktu_pop:<20.4f}"
        f"{waktu_circular:<20.4f}"
    )

print("\nSemua urutan data berhasil diperiksa.")

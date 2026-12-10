import unittest
from unittest.mock import patch
import main


class TestPeminjaman(unittest.TestCase):

    def setUp(self):
        main.katalog = main.Katalog()
        main.antrean = main.CircularQueue(5)
        main.riwayat = main.Riwayat()
        main.undo_stack = main.StackUndo()
        main.formulir = None

    # T1 - Validasi input
    def test_T1_validasi_input(self):
        with patch("builtins.input", side_effect=[
            "00127", "P12", "2"
        ]):
            main.buat_permintaan()

        self.assertEqual(main.formulir.nim, "00127")
        self.assertEqual(main.formulir.jumlah, 2)

    # T2 - Katalog perangkat
    def test_T2_katalog(self):
        hasil = main.katalog.tambah("P50", "Speaker", 2)
        self.assertTrue(hasil)

        duplikat = main.katalog.tambah("P12", "Proyektor Baru", 1)
        self.assertFalse(duplikat)

        penuh = main.katalog.tambah("P60", "Keyboard", 1)
        self.assertFalse(penuh)

    # T3 - Undo perubahan jumlah
    def test_T3_undo(self):
        main.formulir = main.Permintaan("00130", "P25", 1)

        with patch("builtins.input", side_effect=["3", "2"]):
            main.ubah_jumlah()
            main.ubah_jumlah()

        main.undo_perubahan()
        self.assertEqual(main.formulir.jumlah, 3)

        main.undo_perubahan()
        self.assertEqual(main.formulir.jumlah, 1)

        with patch("builtins.input", side_effect=[]):
            main.undo_perubahan()

        self.assertEqual(main.formulir.jumlah, 1)

    # T4 - Circular Queue: FIFO dan perputaran indeks
    def test_T4_circular_queue(self):
        q = main.CircularQueue(5)

        # Masukkan A dan B
        self.assertTrue(q.enqueue("A"))
        self.assertTrue(q.enqueue("B"))

        self.assertEqual(q.front, 0)
        self.assertEqual(q.size, 2)

        # Keluarkan A dan B
        self.assertEqual(q.dequeue(), "A")
        self.assertEqual(q.dequeue(), "B")

        self.assertEqual(q.front, 2)
        self.assertEqual(q.size, 0)

        # Masukkan C, D, dan E
        self.assertTrue(q.enqueue("C"))
        self.assertTrue(q.enqueue("D"))
        self.assertTrue(q.enqueue("E"))

        self.assertEqual(q.size, 3)

        # Pastikan urutan FIFO
        self.assertEqual(q.dequeue(), "C")
        self.assertEqual(q.dequeue(), "D")
        self.assertEqual(q.dequeue(), "E")

        self.assertEqual(q.size, 0)
        self.assertIsNone(q.dequeue())
    
    # T5 - Pelayanan berdasarkan stok
    def test_T5_pelayanan_stok(self):
        main.antrean.enqueue(
            main.Permintaan("00127", "P12", 2)
        )
        main.antrean.enqueue(
            main.Permintaan("00128", "P12", 2)
        )

        main.layani_permintaan()
        main.layani_permintaan()

        perangkat = main.katalog.cari("P12")

        self.assertEqual(perangkat.stok, 1)
        self.assertTrue(main.riwayat.head.berhasil)
        self.assertFalse(main.riwayat.tail.berhasil)
        self.assertEqual(main.riwayat.head.sisa_stok, 1)
        self.assertEqual(main.riwayat.tail.sisa_stok, 1)

    # T6 - Antrean penuh
    def test_T6_antrean_penuh(self):
        for i in range(5):
            main.antrean.enqueue(
                main.Permintaan(str(i), "P12", 1)
            )

        main.formulir = main.Permintaan("00150", "P12", 1)
        main.undo_stack.push(1)

        main.kirim_permintaan()

        self.assertEqual(main.antrean.size, 5)
        self.assertIsNotNone(main.formulir)
        self.assertFalse(main.undo_stack.kosong())

    # T7 - Melayani antrean kosong
    def test_T7_antrean_kosong(self):
        stok_awal = main.katalog.cari("P12").stok

        main.layani_permintaan()

        self.assertEqual(main.antrean.size, 0)
        self.assertIsNone(main.riwayat.head)
        self.assertEqual(main.katalog.cari("P12").stok, stok_awal)


if __name__ == "__main__":
    unittest.main()

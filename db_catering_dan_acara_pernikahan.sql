-- phpMyAdmin SQL Dump
-- version 5.2.3
-- https://www.phpmyadmin.net/
--
-- Host: localhost:3306
-- Generation Time: Dec 09, 2026 at 12:18 PM
-- Server version: 8.4.3
-- PHP Version: 8.3.37

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `db_catering_dan_acara_pernikahan`
--

-- --------------------------------------------------------

--
-- Table structure for table `akun_pengguna`
--

CREATE TABLE `akun_pengguna` (
  `id_user` int NOT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `email` varchar(100) NOT NULL,
  `role` enum('admin','klien','vendor') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `akun_pengguna`
--

INSERT INTO `akun_pengguna` (`id_user`, `username`, `password`, `email`, `role`) VALUES
(1, 'admin01', 'admin123', 'admincatering@gmail.com', 'admin'),
(2, 'andi', 'andi123', 'andi@gmail.com', 'klien'),
(3, 'dapur_ibu', 'doaibu123', 'dapuribu@gmail.com', 'vendor');

-- --------------------------------------------------------

--
-- Table structure for table `detail_menu`
--

CREATE TABLE `detail_menu` (
  `id_detail` int NOT NULL,
  `id_pesanan` int NOT NULL,
  `id_menu` int NOT NULL,
  `jumlah` int NOT NULL,
  `subtotal` decimal(12,0) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `detail_menu`
--

INSERT INTO `detail_menu` (`id_detail`, `id_pesanan`, `id_menu`, `jumlah`, `subtotal`) VALUES
(1, 1, 1, 500, 8500000);

-- --------------------------------------------------------

--
-- Table structure for table `detail_paket`
--

CREATE TABLE `detail_paket` (
  `id_detail_paket` int NOT NULL,
  `id_paket` int NOT NULL,
  `id_menu` int NOT NULL,
  `jumlah` int NOT NULL,
  `harga_satuan` decimal(12,0) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `detail_paket`
--

INSERT INTO `detail_paket` (`id_detail_paket`, `id_paket`, `id_menu`, `jumlah`, `harga_satuan`) VALUES
(1, 1, 1, 500, 5000);

-- --------------------------------------------------------

--
-- Table structure for table `jadwal_pengiriman`
--

CREATE TABLE `jadwal_pengiriman` (
  `id_jadwal` int NOT NULL,
  `id_pesanan` int NOT NULL,
  `tanggal_pengiriman` date NOT NULL,
  `jam_pengiriman` time NOT NULL,
  `alamat_pengiriman` varchar(255) NOT NULL,
  `status_pengiriman` enum('dijadwalkan','dalam_perjalanan','terkirim','gagal') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `jadwal_pengiriman`
--

INSERT INTO `jadwal_pengiriman` (`id_jadwal`, `id_pesanan`, `tanggal_pengiriman`, `jam_pengiriman`, `alamat_pengiriman`, `status_pengiriman`) VALUES
(1, 1, '2026-12-03', '09:30:37', 'plupuh,sragen', 'dalam_perjalanan');

-- --------------------------------------------------------

--
-- Table structure for table `klien`
--

CREATE TABLE `klien` (
  `id_klien` int NOT NULL,
  `id_user` int NOT NULL,
  `nama_klien` varchar(100) NOT NULL,
  `alamat` text NOT NULL,
  `no_telepon` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `klien`
--

INSERT INTO `klien` (`id_klien`, `id_user`, `nama_klien`, `alamat`, `no_telepon`) VALUES
(1, 2, 'andipambudi', 'bendungan,kedawung,sragen', '081234567801');

-- --------------------------------------------------------

--
-- Table structure for table `menu_makanan`
--

CREATE TABLE `menu_makanan` (
  `id_menu` int NOT NULL,
  `id_vendor` int NOT NULL,
  `nama_menu` varchar(100) NOT NULL,
  `deskripsi` text NOT NULL,
  `harga` decimal(12,0) NOT NULL,
  `kategori` varchar(50) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `menu_makanan`
--

INSERT INTO `menu_makanan` (`id_menu`, `id_vendor`, `nama_menu`, `deskripsi`, `harga`, `kategori`) VALUES
(1, 1, 'nasi rendang', 'nasi dengan rendang dan krupuk udang', 5000, 'makanan pokok');

-- --------------------------------------------------------

--
-- Table structure for table `paket_catering`
--

CREATE TABLE `paket_catering` (
  `id_paket` int NOT NULL,
  `id_vendor` int NOT NULL,
  `nama_paket` varchar(100) NOT NULL,
  `harga` decimal(12,0) NOT NULL,
  `deskripsi` text NOT NULL,
  `kapasitas` int NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `paket_catering`
--

INSERT INTO `paket_catering` (`id_paket`, `id_vendor`, `nama_paket`, `harga`, `deskripsi`, `kapasitas`) VALUES
(1, 1, 'peket reguler', 7500000, 'paket komplit untuk acara pernikahan dengan harga hemat.', 500);

-- --------------------------------------------------------

--
-- Table structure for table `pembayaran`
--

CREATE TABLE `pembayaran` (
  `id_pembayaran` int NOT NULL,
  `id_pesanan` int NOT NULL,
  `metode_pembayaran` varchar(50) NOT NULL,
  `jumlah_pembayaran` decimal(12,0) NOT NULL,
  `status_pembayaran` enum('belum_lunas','lunas','dibatalkan') NOT NULL,
  `tanggal_pembayaran` date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `pembayaran`
--

INSERT INTO `pembayaran` (`id_pembayaran`, `id_pesanan`, `metode_pembayaran`, `jumlah_pembayaran`, `status_pembayaran`, `tanggal_pembayaran`) VALUES
(1, 1, 'tunai', 8500000, 'lunas', '2026-12-01');

-- --------------------------------------------------------

--
-- Table structure for table `pesanan_acara`
--

CREATE TABLE `pesanan_acara` (
  `id_pesanan` int NOT NULL,
  `id_klien` int NOT NULL,
  `id_vendor` int NOT NULL,
  `id_paket` int NOT NULL,
  `nama_acara` varchar(100) NOT NULL,
  `tanggal_acara` date NOT NULL,
  `lokasi_acara` varchar(255) NOT NULL,
  `jumlah_tamu` int NOT NULL,
  `total_harga` decimal(12,0) NOT NULL,
  `status_pesanan` enum('menunggu','dikonfirmasi','diproses','selesai','dibatalkan') NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `pesanan_acara`
--

INSERT INTO `pesanan_acara` (`id_pesanan`, `id_klien`, `id_vendor`, `id_paket`, `nama_acara`, `tanggal_acara`, `lokasi_acara`, `jumlah_tamu`, `total_harga`, `status_pesanan`) VALUES
(1, 1, 1, 1, 'pernikahan mas budi', '2026-12-04', 'bendungan,kedawung,sragen', 450, 8500000, 'dikonfirmasi');

-- --------------------------------------------------------

--
-- Table structure for table `vendor_rekanan`
--

CREATE TABLE `vendor_rekanan` (
  `id_vendor` int NOT NULL,
  `id_user` int NOT NULL,
  `nama_vendor` varchar(100) NOT NULL,
  `jenis_vendor` varchar(50) NOT NULL,
  `alamat` text NOT NULL,
  `no_telepon` varchar(20) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

--
-- Dumping data for table `vendor_rekanan`
--

INSERT INTO `vendor_rekanan` (`id_vendor`, `id_user`, `nama_vendor`, `jenis_vendor`, `alamat`, `no_telepon`) VALUES
(1, 3, 'dapur ibu', 'catering pernikahan', 'bendungan,kedawung,sragen', '081234567802');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `akun_pengguna`
--
ALTER TABLE `akun_pengguna`
  ADD PRIMARY KEY (`id_user`),
  ADD UNIQUE KEY `username` (`username`),
  ADD UNIQUE KEY `email` (`email`);

--
-- Indexes for table `detail_menu`
--
ALTER TABLE `detail_menu`
  ADD PRIMARY KEY (`id_detail`),
  ADD KEY `fk_detail_menu_pesanan` (`id_pesanan`),
  ADD KEY `fk_detail_menu` (`id_menu`);

--
-- Indexes for table `detail_paket`
--
ALTER TABLE `detail_paket`
  ADD PRIMARY KEY (`id_detail_paket`),
  ADD KEY `fk_detail_paket_paket` (`id_paket`),
  ADD KEY `fk_detail_paket_menu` (`id_menu`);

--
-- Indexes for table `jadwal_pengiriman`
--
ALTER TABLE `jadwal_pengiriman`
  ADD PRIMARY KEY (`id_jadwal`),
  ADD KEY `fk_jadwal_pesanan` (`id_pesanan`);

--
-- Indexes for table `klien`
--
ALTER TABLE `klien`
  ADD PRIMARY KEY (`id_klien`),
  ADD UNIQUE KEY `id_user` (`id_user`);

--
-- Indexes for table `menu_makanan`
--
ALTER TABLE `menu_makanan`
  ADD PRIMARY KEY (`id_menu`),
  ADD KEY `fk_menu_vendor` (`id_vendor`);

--
-- Indexes for table `paket_catering`
--
ALTER TABLE `paket_catering`
  ADD PRIMARY KEY (`id_paket`),
  ADD KEY `fk_paket_vendor` (`id_vendor`);

--
-- Indexes for table `pembayaran`
--
ALTER TABLE `pembayaran`
  ADD PRIMARY KEY (`id_pembayaran`),
  ADD KEY `fk_pembayaran` (`id_pesanan`);

--
-- Indexes for table `pesanan_acara`
--
ALTER TABLE `pesanan_acara`
  ADD PRIMARY KEY (`id_pesanan`),
  ADD KEY `fk_pesanan_klien` (`id_klien`),
  ADD KEY `fk_pesanan_vendor` (`id_vendor`),
  ADD KEY `fk_pesanan_paket` (`id_paket`);

--
-- Indexes for table `vendor_rekanan`
--
ALTER TABLE `vendor_rekanan`
  ADD PRIMARY KEY (`id_vendor`),
  ADD UNIQUE KEY `id_user` (`id_user`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `akun_pengguna`
--
ALTER TABLE `akun_pengguna`
  MODIFY `id_user` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=4;

--
-- AUTO_INCREMENT for table `detail_menu`
--
ALTER TABLE `detail_menu`
  MODIFY `id_detail` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `detail_paket`
--
ALTER TABLE `detail_paket`
  MODIFY `id_detail_paket` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `jadwal_pengiriman`
--
ALTER TABLE `jadwal_pengiriman`
  MODIFY `id_jadwal` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `klien`
--
ALTER TABLE `klien`
  MODIFY `id_klien` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `menu_makanan`
--
ALTER TABLE `menu_makanan`
  MODIFY `id_menu` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `paket_catering`
--
ALTER TABLE `paket_catering`
  MODIFY `id_paket` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `pembayaran`
--
ALTER TABLE `pembayaran`
  MODIFY `id_pembayaran` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `pesanan_acara`
--
ALTER TABLE `pesanan_acara`
  MODIFY `id_pesanan` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- AUTO_INCREMENT for table `vendor_rekanan`
--
ALTER TABLE `vendor_rekanan`
  MODIFY `id_vendor` int NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=2;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `detail_menu`
--
ALTER TABLE `detail_menu`
  ADD CONSTRAINT `fk_detail_menu` FOREIGN KEY (`id_menu`) REFERENCES `menu_makanan` (`id_menu`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_detail_menu_pesanan` FOREIGN KEY (`id_pesanan`) REFERENCES `pesanan_acara` (`id_pesanan`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `detail_paket`
--
ALTER TABLE `detail_paket`
  ADD CONSTRAINT `fk_detail_paket_menu` FOREIGN KEY (`id_menu`) REFERENCES `menu_makanan` (`id_menu`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_detail_paket_paket` FOREIGN KEY (`id_paket`) REFERENCES `paket_catering` (`id_paket`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `jadwal_pengiriman`
--
ALTER TABLE `jadwal_pengiriman`
  ADD CONSTRAINT `fk_jadwal_pesanan` FOREIGN KEY (`id_pesanan`) REFERENCES `pesanan_acara` (`id_pesanan`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `klien`
--
ALTER TABLE `klien`
  ADD CONSTRAINT `fk_klien_user` FOREIGN KEY (`id_user`) REFERENCES `akun_pengguna` (`id_user`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `menu_makanan`
--
ALTER TABLE `menu_makanan`
  ADD CONSTRAINT `fk_menu_vendor` FOREIGN KEY (`id_vendor`) REFERENCES `vendor_rekanan` (`id_vendor`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `paket_catering`
--
ALTER TABLE `paket_catering`
  ADD CONSTRAINT `fk_paket_vendor` FOREIGN KEY (`id_vendor`) REFERENCES `vendor_rekanan` (`id_vendor`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `pembayaran`
--
ALTER TABLE `pembayaran`
  ADD CONSTRAINT `fk_pembayaran` FOREIGN KEY (`id_pesanan`) REFERENCES `pesanan_acara` (`id_pesanan`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `pesanan_acara`
--
ALTER TABLE `pesanan_acara`
  ADD CONSTRAINT `fk_pesanan_klien` FOREIGN KEY (`id_klien`) REFERENCES `klien` (`id_klien`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_pesanan_paket` FOREIGN KEY (`id_paket`) REFERENCES `paket_catering` (`id_paket`) ON DELETE CASCADE ON UPDATE CASCADE,
  ADD CONSTRAINT `fk_pesanan_vendor` FOREIGN KEY (`id_vendor`) REFERENCES `vendor_rekanan` (`id_vendor`) ON DELETE CASCADE ON UPDATE CASCADE;

--
-- Constraints for table `vendor_rekanan`
--
ALTER TABLE `vendor_rekanan`
  ADD CONSTRAINT `fk_vendor_user` FOREIGN KEY (`id_user`) REFERENCES `akun_pengguna` (`id_user`) ON DELETE CASCADE ON UPDATE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;

-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Mar 07, 2026 at 11:10 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `shs_registration_system`
--

-- --------------------------------------------------------

--
-- Table structure for table `registrations`
--

CREATE TABLE `registrations` (
  `registration_id` int(11) NOT NULL,
  `student_id` int(11) NOT NULL,
  `track` enum('ACADEMIC','TVL') NOT NULL,
  `strand` enum('STEM','ABM','HUMSS','GAS','ICT','HE','IA','AFA') NOT NULL,
  `year_level` enum('Grade 11','Grade 12') NOT NULL,
  `registration_date` date NOT NULL,
  `status` enum('Pending','Approved','Rejected') NOT NULL DEFAULT 'Pending',
  `registrar_id` int(11) DEFAULT NULL,
  `approval_date` date DEFAULT NULL,
  `notes` text DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `school_year` varchar(9) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `registrations`
--

INSERT INTO `registrations` (`registration_id`, `student_id`, `track`, `strand`, `year_level`, `registration_date`, `status`, `registrar_id`, `approval_date`, `notes`, `created_at`, `school_year`) VALUES
(2, 18, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-19', 'Approved', NULL, '2026-02-19', 'Approved by registrar (Validation)', '2026-02-19 11:39:10', ''),
(3, 19, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-19', 'Approved', NULL, '2026-02-19', 'Approved by registrar (Validation)', '2026-02-19 11:47:45', ''),
(4, 20, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-19', 'Approved', NULL, '2026-02-19', 'Approved by registrar (Validation)', '2026-02-19 12:03:16', ''),
(5, 23, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-19', 'Approved', NULL, '2026-02-19', 'Approved by registrar (Validation)', '2026-02-19 12:07:15', ''),
(6, 24, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-19', 'Approved', NULL, '2026-02-19', 'Approved by registrar (Validation)', '2026-02-19 12:08:53', ''),
(7, 25, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-19', 'Approved', NULL, '2026-02-19', 'Approved by registrar (Validation)', '2026-02-19 12:35:33', ''),
(8, 19, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-19', 'Approved', NULL, '2026-02-19', 'Approved by registrar (Validation)', '2026-02-19 12:57:08', ''),
(9, 26, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-19', 'Approved', NULL, '2026-02-19', 'Approved by registrar (Validation)', '2026-02-19 13:11:32', ''),
(10, 27, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-22', 'Approved', 63, '2026-02-22', 'Complete Requirements', '2026-02-22 06:54:05', ''),
(11, 28, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-22', 'Approved', NULL, '2026-02-22', 'Approved by registrar (Validation)', '2026-02-22 07:49:23', ''),
(12, 29, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-22', 'Approved', NULL, '2026-02-22', 'Approved by registrar (Validation)', '2026-02-22 08:37:14', ''),
(13, 30, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-22', 'Approved', NULL, '2026-02-22', 'Approved by registrar (Validation)', '2026-02-22 08:56:04', ''),
(14, 31, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-22', 'Approved', NULL, '2026-02-22', 'Approved by registrar (Validation)', '2026-02-22 09:01:32', ''),
(15, 32, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', NULL, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 06:47:52', ''),
(16, 33, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', NULL, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 06:54:38', ''),
(17, 33, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', NULL, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 07:07:26', ''),
(18, 34, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', NULL, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 07:12:57', ''),
(19, 35, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', NULL, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 07:18:01', ''),
(20, 36, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', NULL, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 07:31:27', ''),
(21, 37, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', NULL, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 07:40:40', ''),
(22, 38, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', 63, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 07:46:53', ''),
(23, 39, 'ACADEMIC', 'STEM', 'Grade 11', '2026-02-23', 'Approved', 63, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 10:05:39', ''),
(24, 1, 'ACADEMIC', 'ABM', 'Grade 11', '2026-02-23', 'Pending', NULL, NULL, NULL, '2026-02-23 11:44:18', ''),
(25, 40, '', 'AFA', 'Grade 11', '2026-02-23', 'Approved', 63, '2026-02-23', 'Approved by registrar (Validation)', '2026-02-23 15:22:59', ''),
(26, 41, '', 'AFA', 'Grade 11', '2026-02-25', 'Approved', 63, '2026-02-25', 'Approved by registrar (Validation)', '2026-02-24 17:09:30', '');

-- --------------------------------------------------------

--
-- Table structure for table `students`
--

CREATE TABLE `students` (
  `student_id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `lrn` varchar(20) NOT NULL,
  `first_name` varchar(100) NOT NULL,
  `middle_name` varchar(100) DEFAULT NULL,
  `last_name` varchar(100) NOT NULL,
  `age` int(11) DEFAULT NULL,
  `birth_date` date DEFAULT NULL,
  `gender` enum('Male','Female','Other') DEFAULT NULL,
  `email` varchar(100) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `address` text DEFAULT NULL,
  `guardian_name` varchar(150) DEFAULT NULL,
  `guardian_phone` varchar(20) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `students`
--

INSERT INTO `students` (`student_id`, `user_id`, `lrn`, `first_name`, `middle_name`, `last_name`, `age`, `birth_date`, `gender`, `email`, `phone`, `address`, `guardian_name`, `guardian_phone`, `created_at`) VALUES
(18, 67, '12666110093', 'Julia', 'Lumawag', 'Burias', 20, '2005-12-04', 'Female', 'buriasjulia@gmail.com', '09532471364', 'Purok 1b, North Poblacion, Maramag, 8714, Bukidnon', 'Beatriz Burias', '09067740973', '2026-02-12 16:08:33'),
(19, 68, '126666110099', 'Kath', 'Laurinillo', 'Salvacion', 20, '2005-11-09', 'Female', 'kath@gmail.com', '09563487525', 'Purok 5, Maharlika Maa, Davao City, Davao City, 8000', 'Karen Salvacion', '09563487124', '2026-02-12 16:46:09'),
(20, 69, '126666110095', 'Chesca', 'Burias', 'Sagarino', 19, '2006-07-30', 'Female', 'chesca@gmail.com', '09264578149', 'Purok 1-b, North Poblacion, Maramag, Bukidnon, 8714', 'Chiara Burias', '09327814597', '2026-02-16 17:20:38'),
(21, 70, 'dlidka', 'sdbjad', 'dnkjjd', 'dadjk', 21, '2005-02-17', 'Female', 'dbvdhh@gmail.com', '06454212245', 'Purok 2b, North, ssssss, dsad, 1244', 'aMBSDJ hajhjsa', NULL, '2026-02-16 18:48:21'),
(22, 71, 'ccc x', 'cxzcz', 'cxml l,', ',.', 0, '2026-02-17', 'Male', 'vcx vx', 'cx vx', 'c, cx, cxxc, vxcv, v cxv', 'vdvvc vvm,xc', '2345667', '2026-02-16 18:53:47'),
(23, 73, '126666110098', 'Tiffany', 'Matias', 'Yap', 20, '2005-06-20', 'Female', 'tiff@gmail.com', '09154789242', 'Purok-35, Catalunan Pequeno, Davao City, Davao City, 8000', 'Mark Yap', '09154789287', '2026-02-19 12:07:15'),
(24, 74, '126666110096', 'Karla', 'Ampon', 'Ratilla', 19, '2006-12-30', 'Female', 'karla@gmail.com', '09154789257', 'Purok 35, Maharlika, Maa, Davao City, 8000', 'Kent Ratilla', '09154789547', '2026-02-19 12:08:53'),
(25, 75, '1126666110096', 'Zachary', 'Ama', 'Burias', 20, '2005-03-02', 'Male', 'zach@gmail.com', '09168754295', 'Purok 4, Kalasunggay, Malaybalay City, Bukidnon, 8714', 'Pearl Burias', '09168754987', '2026-02-19 12:35:33'),
(26, 76, '1266661111', 'Chiara', 'Lumawag', 'Frany', 20, '2005-05-10', 'Female', 'chiara@gmail.com', '09658724594', 'Purok 1-A, North Poblacion, Maramag, Bukidnon, 8714', 'Bea Burias', '09658724685', '2026-02-19 13:11:32'),
(27, 77, '11266661002', 'Stacy', 'Mercado', 'Alvarez', 20, '2005-05-04', 'Female', 'stacy@gmail.com', '09057740916', 'Purok 1A, South Poblacion, Maramag, Bukidnon, 8714', 'Andy Alvarez', '09057740932', '2026-02-22 06:54:05'),
(28, 78, '126666110003', 'Noimei', 'Sanchez', 'Gonzales', 21, '2004-12-21', 'Female', 'gonzales@gmail.com', '09654987125', 'Purok 2 -B, South Poblacion, Maramag, Bukidnon, 8714', 'Clare Gonzales', '09650987125', '2026-02-22 07:49:23'),
(29, 79, '126666100004', 'Mark', 'Cortez', 'Brasil', 20, '2005-03-08', 'Male', 'mark@gmail.com', '0935784122', 'Purok 3- A, South Poblacion, Maramag, Bukidnon, 8714', 'Hazel Brasil', '0935784136', '2026-02-22 08:37:14'),
(30, 80, '126666110005', 'Ian', 'Manalo', 'Garchi', 20, '2005-07-21', 'Male', 'ian@gmail.com', '09457125489', 'Purok 3-B, North Poblacion, Maramag, Bukidnon, 8714', 'Aira Garchi', '09457125432', '2026-02-22 08:56:04'),
(31, 81, '1266661100006', 'Shiu', 'Santi', 'Ocampo', 20, '2005-05-10', 'Female', 'ocampo@gmail.com', '09685471295', 'Purok 2-B, South Poblacion, Maramag, Bukidnon, 8714', 'Jaja Ocampo', '09685471658', '2026-02-22 09:01:32'),
(32, 82, '1126666110004', 'Loren', 'Uy', 'Yeki', 19, '2006-10-17', 'Female', 'loren@gmail.com', '09584763243', 'Purok 3- B, South Poblacion, Maramag, Bukidnon, 8714', 'Salma Yeki', '09584763287', '2026-02-23 06:47:52'),
(33, 83, '126666110006', 'Kirsten', 'Yap', 'Soberano', 20, '2005-02-24', 'Female', 'kyla@gmail.com', '09654789129', 'Purok 1, South Poblacion, Maramag, Bukidnon, 8714', 'Hannah Soberano', '09654789187', '2026-02-23 06:54:38'),
(34, 85, '126666110008', 'Zharynne', 'Lauronilla', 'Salvacion', 20, '2005-06-29', 'Female', 'salvacion@gmail.com', '09545498173', 'Purok 1-b, North Poblacion, Maramag, Bukidnon, 8714', 'Rey Salvacion', '09545498173', '2026-02-23 07:12:57'),
(35, 86, '12666611010', 'Vince', 'Hoy', 'Ti', 20, '2005-05-04', 'Male', 'vince@gmail.com', '09854124783', 'Purok 3-B, South Poblacion, Maramag, Bukidnon, 8714', 'Mich Ti', '09854124796', '2026-02-23 07:18:01'),
(36, 87, '126666110111', 'Karen', 'Lee', 'Ye', 21, '2005-02-16', 'Female', 'karen@gmail.com', '09551814955', 'Purok 3-A, South Poblacion, Maramag, Bukidnon, 8714', 'Rey Ye', '09551814988', '2026-02-23 07:31:27'),
(37, 88, '126666110112', 'John', 'Morong', 'Bernett', 20, '2005-08-24', 'Male', 'bernett@gmail.com', '09556756432', 'Purok 28, Maharlika Maa, Davao City, Davao Del Sur, 8000', 'Harvey Morong', '09556756485', '2026-02-23 07:40:40'),
(38, 89, '126666110113', 'Brylle', 'Lauronilla', 'Salvacion', 20, '2005-05-18', 'Male', 'brylle@gmail.com', '09523155482', 'Purok 1-B, North Poblacion, Maramag, Bukidnon, 8714', 'Nita Lauronilla', '09523155487', '2026-02-23 07:46:53'),
(39, 90, '126666110013', 'Sara', 'Ng', 'Lin', 20, '2005-09-21', 'Female', 'sara@gmail.com', '09975214368', 'Purok 1-B, North Poblacion, Maramag, Bukidnon, 8714', 'Andrei Lazar', '09975214334', '2026-02-23 10:05:39'),
(40, 91, '126666110064', 'Novy', 'Acevedo', 'Madelo', 20, '2005-06-16', 'Female', 'novy@gmail.com', '09852146155', 'Purok 1-B, North Poblacion, Maramag, Bukidnon, 8714', 'Kristen Madelo', '09852146154', '2026-02-23 15:22:59'),
(41, 92, '1266661100014', 'Alexis', 'Secuya', 'Palicte', 20, '2005-09-02', 'Male', 'alexis@gmail.com', '09547812487', 'Purok 1-B, Nort POblacion, Maramag, Bukidnon, 8714', 'Genely Palicte', '09547812445', '2026-02-24 17:09:30');

-- --------------------------------------------------------

--
-- Table structure for table `transactions`
--

CREATE TABLE `transactions` (
  `transaction_id` int(11) NOT NULL,
  `registration_id` int(11) DEFAULT NULL,
  `transaction_type` varchar(255) DEFAULT NULL,
  `description` longtext DEFAULT NULL,
  `performed_by` int(11) DEFAULT NULL,
  `transaction_date` timestamp NOT NULL DEFAULT current_timestamp()
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `transactions`
--

INSERT INTO `transactions` (`transaction_id`, `registration_id`, `transaction_type`, `description`, `performed_by`, `transaction_date`) VALUES
(1, 7, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-19 12:35:36'),
(2, 7, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260219203536-01b6\", \"student_id\": 25, \"registrar_id\": null, \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260219203536-01b6</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-19 20:35:36</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 1126666110096</p>\\n                    <p><strong>Student Name:</strong> Zachary Ama Burias</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> </p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260219203536-01b6\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\"}}', NULL, '2026-02-19 12:35:36'),
(3, 8, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-19 12:57:12'),
(4, 8, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260219205712-777e\", \"student_id\": 19, \"registrar_id\": null, \"registrar_username\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260219205712-777e</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-19 20:57:12</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110099</p>\\n                    <p><strong>Student Name:</strong> Kath Laurinillo Salvacion</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> </p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260219205712-777e\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_username\": \"\", \"registrar_id\": null}}', NULL, '2026-02-19 12:57:12'),
(5, 9, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-19 13:13:18'),
(6, 9, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260219211318-6d61\", \"student_id\": 26, \"registrar_id\": null, \"registrar_username\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260219211318-6d61</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-19 21:13:18</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 1266661111</p>\\n                    <p><strong>Student Name:</strong> Chiara Lumawag Frany</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> </p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260219211318-6d61\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_username\": \"\", \"registrar_id\": null}}', NULL, '2026-02-19 13:13:18'),
(7, 10, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-22 06:54:16'),
(8, 10, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260222145416-b9f9\", \"student_id\": 27, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260222145416-b9f9</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-22 14:54:16</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 11266661002</p>\\n                    <p><strong>Student Name:</strong> Stacy Mercado Alvarez</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> </p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260222145416-b9f9\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-22 06:54:16'),
(9, 10, 'Registration Approved', 'Student approved', 63, '2026-02-22 07:24:13'),
(10, 11, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-22 07:49:30'),
(11, 11, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260222154930-e426\", \"student_id\": 28, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260222154930-e426</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-22 15:49:30</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110003</p>\\n                    <p><strong>Student Name:</strong> Noimei Sanchez Gonzales</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> gonzales@gmail.com</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260222154930-e426\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-22 07:49:30'),
(12, 12, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-22 08:37:19'),
(13, 12, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260222163719-a451\", \"student_id\": 29, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260222163719-a451</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-22 16:37:19</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666100004</p>\\n                    <p><strong>Student Name:</strong> Mark Cortez Brasil</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> mark@gmail.com</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260222163719-a451\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-22 08:37:19'),
(14, 13, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-22 08:56:09'),
(15, 13, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260222165609-653c\", \"student_id\": 30, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260222165609-653c</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-22 16:56:09</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110005</p>\\n                    <p><strong>Student Name:</strong> Ian Manalo Garchi</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Unknown Registrar</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260222165609-653c\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-22 08:56:09'),
(16, 14, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-22 09:01:37'),
(17, 14, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260222170137-c62b\", \"student_id\": 31, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260222170137-c62b</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-22 17:01:37</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 1266661100006</p>\\n                    <p><strong>Student Name:</strong> Shiu Santi Ocampo</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Unknown Registrar</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260222170137-c62b\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-22 09:01:37'),
(18, 15, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-23 06:47:58'),
(19, 15, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223144758-cb95\", \"student_id\": 32, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223144758-cb95</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 14:47:58</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 1126666110004</p>\\n                    <p><strong>Student Name:</strong> Loren Uy Yeki</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Unknown Registrar</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260223144758-cb95\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-23 06:47:58'),
(20, 16, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-23 06:57:03'),
(21, 16, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223145703-f70f\", \"student_id\": 33, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223145703-f70f</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 14:57:03</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110006</p>\\n                    <p><strong>Student Name:</strong> Kyla Tee Linda</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> </p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260223145703-f70f\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-23 06:57:03'),
(22, 17, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-23 07:07:31'),
(23, 17, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223150731-7a8d\", \"student_id\": 33, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223150731-7a8d</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 15:07:31</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110006</p>\\n                    <p><strong>Student Name:</strong> Kirsten Yap Soberano</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Unknown Registrar</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260223150731-7a8d\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-23 07:07:31'),
(24, 18, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-23 07:13:01'),
(25, 18, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223151301-868d\", \"student_id\": 34, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223151301-868d</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 15:13:01</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110008</p>\\n                    <p><strong>Student Name:</strong> Zharynne Lauronilla Salvacion</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Unknown Registrar</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260223151301-868d\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-23 07:13:01'),
(26, 19, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-23 07:18:06'),
(27, 19, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223151807-f931\", \"student_id\": 35, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223151807-f931</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 15:18:07</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 12666611010</p>\\n                    <p><strong>Student Name:</strong> Vince Hoy Ti</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Unknown Registrar</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260223151807-f931\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-23 07:18:07'),
(28, 20, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-23 07:31:34'),
(29, 20, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223153134-2a8c\", \"student_id\": 36, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223153134-2a8c</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 15:31:34</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110111</p>\\n                    <p><strong>Student Name:</strong> Karen Lee Ye</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Unknown Registrar</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260223153134-2a8c\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-23 07:31:34'),
(30, 21, 'Registration Approved', 'Approved by registrar (Validation)', NULL, '2026-02-23 07:40:46'),
(31, 21, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223154046-4083\", \"student_id\": 37, \"registrar_id\": null, \"registrar_name\": \"\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223154046-4083</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 15:40:46</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110112</p>\\n                    <p><strong>Student Name:</strong> John Morong Bernett</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Unknown Registrar</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \", \"metadata\": {\"receipt_number\": \"RCPT-20260223154046-4083\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": null, \"registrar_name\": \"\"}}', NULL, '2026-02-23 07:40:46'),
(32, 22, 'Registration Approved', 'Approved by registrar (Validation)', 63, '2026-02-23 07:46:59'),
(33, 22, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223154659-2a35\", \"student_id\": 38, \"registrar_id\": 63, \"registrar_name\": \"Maria Santos\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223154659-2a35</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 15:46:59</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110113</p>\\n                    <p><strong>Student Name:</strong> Brylle Lauronilla Salvacion</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Maria Santos</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \\n<div style=\\\"margin-top:10px; font-size:12px;\\\"><b>Registrar:</b> Maria Santos</div>\\n\", \"metadata\": {\"receipt_number\": \"RCPT-20260223154659-2a35\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": 63, \"registrar_name\": \"Maria Santos\"}}', 63, '2026-02-23 07:46:59'),
(34, 23, 'Registration Approved', 'Approved by registrar (Validation)', 63, '2026-02-23 10:06:00'),
(35, 23, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223180600-c7a6\", \"student_id\": 39, \"registrar_id\": 63, \"registrar_name\": \"Maria Santos\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223180600-c7a6</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 18:06:00</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110013</p>\\n                    <p><strong>Student Name:</strong> Sara Ng Lin</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> STEM</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Maria Santos</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \\n<div style=\\\"margin-top:10px; font-size:12px;\\\"><b>Registrar:</b> Maria Santos</div>\\n\", \"metadata\": {\"receipt_number\": \"RCPT-20260223180600-c7a6\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"STEM\", \"registrar_id\": 63, \"registrar_name\": \"Maria Santos\"}}', 63, '2026-02-23 10:06:00'),
(36, 25, 'Registration Approved', 'Approved by registrar (Validation)', 63, '2026-02-23 15:23:03'),
(37, 25, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260223232303-8e71\", \"student_id\": 40, \"registrar_id\": 63, \"registrar_name\": \"Maria Santos\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260223232303-8e71</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-23 23:23:03</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 126666110064</p>\\n                    <p><strong>Student Name:</strong> Novy Acevedo Madelo</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> AFA</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Maria Santos</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \\n<div style=\\\"margin-top:10px; font-size:12px;\\\"><b>Registrar:</b> Maria Santos</div>\\n\", \"metadata\": {\"receipt_number\": \"RCPT-20260223232303-8e71\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"AFA\", \"registrar_id\": 63, \"registrar_name\": \"Maria Santos\"}}', 63, '2026-02-23 15:23:04'),
(38, 26, 'Registration Approved', 'Approved by registrar (Validation)', 63, '2026-02-24 17:09:36'),
(39, 26, 'Registration Receipt', '{\"type\": \"registration_receipt\", \"receipt_number\": \"RCPT-20260225010936-0b11\", \"student_id\": 41, \"registrar_id\": 63, \"registrar_name\": \"Maria Santos\", \"html\": \"\\n                    <html>\\n                    <head><meta charset=\'utf-8\'><title>Registration Receipt</title></head>\\n                    <body style=\'font-family:Segoe UI, Arial, sans-serif; color:#000\'>\\n                    <h2>SHS Registration System</h2>\\n                    <h3>Registration Approval Receipt</h3>\\n                    <p><strong>Receipt No:</strong> RCPT-20260225010936-0b11</p>\\n                    <p><strong>Date / Time:</strong> 2026-02-25 01:09:36</p>\\n                    <hr/>\\n                    <p><strong>LRN:</strong> 1266661100014</p>\\n                    <p><strong>Student Name:</strong> Alexis Secuya Palicte</p>\\n                    <p><strong>Grade Level:</strong> Grade 11</p>\\n                    <p><strong>Strand:</strong> AFA</p>\\n                    <p><strong>School Year:</strong> 2025-2026</p>\\n                    <p><strong>Registration Status:</strong> Approved</p>\\n                    <p><strong>Registrar:</strong> Maria Santos</p>\\n                    <hr/>\\n                    <p>Thank you. Registration has been approved.</p>\\n                    </body></html>\\n                    \\n<div style=\\\"margin-top:10px; font-size:12px;\\\"><b>Registrar:</b> Maria Santos</div>\\n\", \"metadata\": {\"receipt_number\": \"RCPT-20260225010936-0b11\", \"school_year\": \"2025-2026\", \"status\": \"Approved\", \"grade_level\": \"Grade 11\", \"strand\": \"AFA\", \"registrar_id\": 63, \"registrar_name\": \"Maria Santos\"}}', 63, '2026-02-24 17:09:36');

-- --------------------------------------------------------

--
-- Table structure for table `users`
--

CREATE TABLE `users` (
  `user_id` int(11) NOT NULL,
  `staff_code` varchar(10) DEFAULT NULL,
  `username` varchar(50) NOT NULL,
  `password` varchar(255) NOT NULL,
  `role` enum('Admin','Registrar','Student') NOT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  `status` enum('ACTIVE','INACTIVE') DEFAULT 'ACTIVE',
  `display_name` varchar(255) DEFAULT ''
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `users`
--

INSERT INTO `users` (`user_id`, `staff_code`, `username`, `password`, `role`, `created_at`, `status`, `display_name`) VALUES
(1, NULL, 'admin', '$2b$12$X3Egv9SG3FZG1EgqUPU9lOdbl3q5A3TMwAu9H/N.f1KStvA9Le7zG', 'Admin', '2026-01-22 11:48:29', 'ACTIVE', ''),
(63, 'REG-001', 'reg@sample.com', '$2b$12$UeFX/CqIxHLWpXE/Mzt0teipl8LcoCsgao.kVtWpGQhivnvRSfGk.', 'Registrar', '2026-02-03 08:00:01', 'ACTIVE', 'Maria Santos'),
(64, 'REG-002', 'reg2@sample.com', '$2b$12$8fX1aeJdB3.SzboKfa7WEOsdAhWeG8g53ZchTOdmngbygBp0hGhJa', 'Registrar', '2026-02-03 08:00:29', 'ACTIVE', 'Juan Dela Cruz'),
(65, 'REG-003', 'reg3@sample.com', '$2b$12$tEON8LPfZesCtEnhzpZyY.7xPckf5uFe.pOd2xi.zMSIGEZvIHela', 'Registrar', '2026-02-03 08:00:58', 'ACTIVE', 'Registrar3'),
(66, 'REG-004', 'reg4@gmail.com', '$2b$12$wg/135ao5juiVF6nuUTVA.BKbgpcZYuAhBMqf.GNeB86SCD6.VjVi', 'Registrar', '2026-02-03 08:01:18', 'ACTIVE', 'Registrar4'),
(67, NULL, 'buriasjulia@gmail.com', '$2b$12$Bg6Yk0OEO6tD3sriAR2QQuE4Sst2DCPTamCFxo6/I0zlK8ZISz1pi', 'Student', '2026-02-12 16:08:33', 'ACTIVE', ''),
(68, NULL, 'kath@gmail.com', '$2b$12$TVaFhAHDeduYPqUD88FTS.4NHyYTUrbsYADS3Bs69/3C7BON2lchW', 'Student', '2026-02-12 16:46:08', 'ACTIVE', ''),
(69, NULL, 'chesca@gmail.com', '$2b$12$BH.fWZetdIJAer3VNBAq0.hEO/JECXJqwZC1IKF5vJjrLHDWoVGfm', 'Student', '2026-02-16 17:20:38', 'ACTIVE', ''),
(70, NULL, 'dbvdhh@gmail.com', '$2b$12$G9MVV6ZbEYZG1uj6Zstpeex15BXo4/JtDBhPTMVcpFJalnOD3wO.y', 'Student', '2026-02-16 18:48:21', 'ACTIVE', ''),
(71, NULL, 'vcx vx', '$2b$12$u0SfSXjg57TgN1iW6T3sR.2xz8g1DjBCAv9PDHeIDQiUZept3dKUK', 'Student', '2026-02-16 18:53:47', 'ACTIVE', ''),
(72, NULL, 'bianca@gmail.com', '$2b$12$AqrMF3hLe1AEWVg8jdczLubf7.ipBJqVZ1EdJUiqVvdpgzvQDiudW', 'Student', '2026-02-19 11:47:45', 'ACTIVE', ''),
(73, NULL, 'tiff@gmail.com', '$2b$12$LRCCYtCNr50R54HG1CHiseGrnETvIVWppHaMrS3VZZxRIlLxjpizq', 'Student', '2026-02-19 12:07:15', 'ACTIVE', ''),
(74, NULL, 'karla@gmail.com', '$2b$12$W3Y1oeSG3X8qzsOLR4ifiuA62JwDlSHeOuX56GIDH6NQJeqeQqCa.', 'Student', '2026-02-19 12:08:53', 'ACTIVE', ''),
(75, NULL, 'zach@gmail.com', '$2b$12$LUS7qLRSxBx2kAK8DitpSuP9x0vDyojg8nFCoBOT6gKb/PL1d0IjG', 'Student', '2026-02-19 12:35:33', 'ACTIVE', ''),
(76, NULL, 'chiara@gmail.com', '$2b$12$R3OZQPTuylQYcqc.5w18E.0jv9cq9svrQ4NGagebfGDDolmK07unm', 'Student', '2026-02-19 13:11:32', 'ACTIVE', ''),
(77, NULL, 'stacy@gmail.com', '$2b$12$8hjIuS1Nc.Sn8a1TNlsvDu/XVPs.yKxIql650G6h1V.AfxJ31nYAu', 'Student', '2026-02-22 06:54:05', 'ACTIVE', ''),
(78, NULL, 'gonzales@gmail.com', '$2b$12$2ilBQw72wDkN6DgCgx6uT.7WpwmDYOho4V4MahqImdkZJSxRq/nL2', 'Student', '2026-02-22 07:49:23', 'ACTIVE', ''),
(79, NULL, 'mark@gmail.com', '$2b$12$ictRtbqhO0C9FI/v.incs.krds0p2UWbBPbs6ryacO17c29SRiRA.', 'Student', '2026-02-22 08:37:14', 'ACTIVE', ''),
(80, NULL, 'ian@gmail.com', '$2b$12$0EGw/fsrrFjSeI6GplWhz.30MUWjecX7xI6cczA1M3G8Mft8Zc5vK', 'Student', '2026-02-22 08:56:04', 'ACTIVE', ''),
(81, NULL, 'ocampo@gmail.com', '$2b$12$ptIDXyVCmkAi3FcbFpQCeO0Ct56WfwvC7PhNQDP5B91GtB8pgzbHC', 'Student', '2026-02-22 09:01:32', 'INACTIVE', ''),
(82, NULL, 'loren@gmail.com', '$2b$12$2UbER16pzVE0JWkJJk0x/.sKPOpQG/lcX69gaM5tFSIT9KW1.pdT6', 'Student', '2026-02-23 06:47:52', 'INACTIVE', ''),
(83, NULL, 'kyla@gmail.com', '$2b$12$q1NPtUt4971yMlUgPMLmzudqW4anbctXtuN.4hNoMBxstrIUB.cZW', 'Student', '2026-02-23 06:54:38', 'INACTIVE', ''),
(84, NULL, 'kirsten@gmail.com', '$2b$12$ddl.6hlbx/ymJbwwhk2OzOslFPSXdtAW0lHn6AJXYIkIxz1LkTtqi', 'Student', '2026-02-23 07:07:26', 'ACTIVE', ''),
(85, NULL, 'salvacion@gmail.com', '$2b$12$bsT1HakTwUlO8LVmmf8Vx.8IUdZgD3wW1nXU1wnFqaH28yVIWsP86', 'Student', '2026-02-23 07:12:57', 'INACTIVE', ''),
(86, NULL, 'vince@gmail.com', '$2b$12$tJSAuXjlDj28xdwuRczHL.xYfOFhUyOL3hGQFjRb80xWnRxVbIWYe', 'Student', '2026-02-23 07:18:01', 'INACTIVE', ''),
(87, NULL, 'karen@gmail.com', '$2b$12$AOu8B.8NfMI0H03IEDhHqu1BF9sbQaEansj.fiY0Sr8B/ac.HL0aS', 'Student', '2026-02-23 07:31:27', 'INACTIVE', ''),
(88, NULL, 'bernett@gmail.com', '$2b$12$LWTPpGMq52VdkgPN.KHxW.AAgj.fCctdHIldycwVRx.lHrbW73ok2', 'Student', '2026-02-23 07:40:40', 'INACTIVE', ''),
(89, NULL, 'brylle@gmail.com', '$2b$12$Y1IvRVXuySoOox8uvWG6AekFffi0Um.wcNT71pwjBWIDKv24qTUZq', 'Student', '2026-02-23 07:46:53', 'INACTIVE', ''),
(90, NULL, 'sara@gmail.com', '$2b$12$ohdxvklQ94yipqX/S5zx0.n11IlIhe71parjqXlwxAsTDWEuKClZ2', 'Student', '2026-02-23 10:05:39', 'INACTIVE', ''),
(91, NULL, 'novy@gmail.com', '$2b$12$21fAgasu5gMdyqhXE24LNO7pLz80T6Y2Qi3xVP00hlDKk/dknHiW6', 'Student', '2026-02-23 15:22:59', 'INACTIVE', ''),
(92, NULL, 'alexis@gmail.com', '$2b$12$URHNcsyc5vZcmV0tQAUgjug9WkFLnaPxdTPqywuN7XJIdjjViWYfe', 'Student', '2026-02-24 17:09:30', 'INACTIVE', '');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `registrations`
--
ALTER TABLE `registrations`
  ADD PRIMARY KEY (`registration_id`);

--
-- Indexes for table `students`
--
ALTER TABLE `students`
  ADD PRIMARY KEY (`student_id`),
  ADD UNIQUE KEY `unique_student_lrn` (`lrn`),
  ADD UNIQUE KEY `unique_student_user` (`user_id`);

--
-- Indexes for table `transactions`
--
ALTER TABLE `transactions`
  ADD PRIMARY KEY (`transaction_id`);

--
-- Indexes for table `users`
--
ALTER TABLE `users`
  ADD PRIMARY KEY (`user_id`),
  ADD UNIQUE KEY `username` (`username`),
  ADD UNIQUE KEY `uq_staff_code` (`staff_code`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `registrations`
--
ALTER TABLE `registrations`
  MODIFY `registration_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=27;

--
-- AUTO_INCREMENT for table `students`
--
ALTER TABLE `students`
  MODIFY `student_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=42;

--
-- AUTO_INCREMENT for table `transactions`
--
ALTER TABLE `transactions`
  MODIFY `transaction_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=40;

--
-- AUTO_INCREMENT for table `users`
--
ALTER TABLE `users`
  MODIFY `user_id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=93;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `students`
--
ALTER TABLE `students`
  ADD CONSTRAINT `fk_students_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE;
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;

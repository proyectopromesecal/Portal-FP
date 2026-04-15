<?php
// api/config.php - Database Configuration for SQL Server 2014

// Allow CORS
header("Access-Control-Allow-Origin: *");
header("Access-Control-Allow-Methods: GET, POST, PUT, DELETE, OPTIONS");
header("Access-Control-Allow-Headers: Content-Type, Authorization, X-Requested-With");

if ($_SERVER['REQUEST_METHOD'] == 'OPTIONS') {
    exit;
}

// Database parameters
$host = "172.125.70.71";
$dbname = "FarmaciasDB";
$user = "sa";
$pass = "Farmacia123";

try {
    // For Linux connecting to SQL Server 2014, dblib is often the most reliable
    // If running on Windows with IIS, use "sqlsrv:Server=$host;Database=$dbname"
    $dsn = "dblib:host=$host;dbname=$dbname";
    
    $pdo = new PDO($dsn, $user, $pass);
    $pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
    $pdo->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
    
} catch (PDOException $e) {
    header('Content-Type: application/json', true, 500);
    echo json_encode([
        "error" => "Connection failed",
        "details" => $e->getMessage()
    ]);
    exit;
}
?>

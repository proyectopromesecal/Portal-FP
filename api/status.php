<?php
// api/status.php - Ping IP status
header('Content-Type: application/json');
require_once 'config.php';

$id = isset($_GET['id']) ? intval($_GET['id']) : null;

if (!$id) {
    http_response_code(400);
    echo json_encode(["message" => "ID required"]);
    exit;
}

try {
    // Get IP of the pharmacy
    $stmt = $pdo->prepare("SELECT ip, nombre FROM farmacias WHERE id = ?");
    $stmt->execute([$id]);
    $farmacia = $stmt->fetch();

    if (!$farmacia || empty($farmacia['ip'])) {
        echo json_encode([
            "status" => "error",
            "message" => "IP not found for this pharmacy",
            "online" => false
        ]);
        exit;
    }

    $ip = $farmacia['ip'];
    $online = false;
    $output = [];
    $result = -1;

    // Check OS for correct ping command
    if (stristr(PHP_OS, 'WIN')) {
        exec("ping -n 1 -w 1000 $ip", $output, $result);
    } else {
        exec("ping -c 1 -W 1 $ip", $output, $result);
    }

    $online = ($result === 0);
    $estado_conexion = $online ? 1 : 2; // 1: Online, 2: Offline
    $fecha = date("Y-m-d H:i:s");

    // Update database
    $stmt = $pdo->prepare("UPDATE farmacias SET estado_conexion = ?, fecha_ultimo_chequeo = ? WHERE id = ?");
    $stmt->execute([$estado_conexion, $fecha, $id]);

    echo json_encode([
        "id" => $id,
        "nombre" => $farmacia['nombre'],
        "ip" => $ip,
        "online" => $online,
        "status" => $online ? "online" : "offline",
        "last_check" => $fecha
    ]);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["error" => $e->getMessage()]);
}
?>

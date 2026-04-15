<?php
// api/stats.php - Dashboard Statistics
header('Content-Type: application/json');
require_once 'config.php';

try {
    // Total pharmacies
    $stmt = $pdo->query("SELECT COUNT(*) as total FROM farmacias");
    $total = $stmt->fetch()['total'];

    // Stats by region
    $stmt = $pdo->query("SELECT region, COUNT(*) as count FROM farmacias WHERE region IS NOT NULL GROUP BY region");
    $byRegion = $stmt->fetchAll();

    // Stats by category
    $stmt = $pdo->query("SELECT categoria, COUNT(*) as count FROM farmacias WHERE categoria IS NOT NULL GROUP BY categoria");
    $byCategory = $stmt->fetchAll();

    // Stats by status (active/inactive)
    $stmt = $pdo->query("SELECT estado, COUNT(*) as count FROM farmacias GROUP BY estado");
    $byStatus = $stmt->fetchAll();

    // Stats by connection status
    $stmt = $pdo->query("SELECT estado_conexion, COUNT(*) as count FROM farmacias GROUP BY estado_conexion");
    $byConnection = $stmt->fetchAll();

    echo json_encode([
        "total" => intval($total),
        "por_region" => $byRegion,
        "por_categoria" => $byCategory,
        "por_estado" => $byStatus,
        "por_conexion" => $byConnection
    ]);

} catch (Exception $e) {
    http_response_code(500);
    echo json_encode(["error" => $e->getMessage()]);
}
?>

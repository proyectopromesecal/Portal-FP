<?php
// api/farmacias.php - CRUD for Farmacias
header('Content-Type: application/json');
require_once 'config.php';

$method = $_SERVER['REQUEST_METHOD'];
$id = isset($_GET['id']) ? intval($_GET['id']) : null;

switch ($method) {
    case 'GET':
        if ($id) {
            get_one($id);
        } else {
            get_all();
        }
        break;
    case 'POST':
        create();
        break;
    case 'PUT':
        update($id);
        break;
    case 'DELETE':
        delete($id);
        break;
    default:
        echo json_encode(["message" => "Method not allowed"]);
        break;
}

function get_all() {
    global $pdo;
    try {
        $stmt = $pdo->query("SELECT * FROM farmacias ORDER BY nombre ASC");
        $results = $stmt->fetchAll();
        echo json_encode($results);
    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode(["error" => $e->getMessage()]);
    }
}

function get_one($id) {
    global $pdo;
    try {
        $stmt = $pdo->prepare("SELECT * FROM farmacias WHERE id = ?");
        $stmt->execute([$id]);
        $result = $stmt->fetch();
        if ($result) {
            echo json_encode($result);
        } else {
            http_response_code(404);
            echo json_encode(["message" => "Pharmacy not found"]);
        }
    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode(["error" => $e->getMessage()]);
    }
}

function create() {
    global $pdo;
    $data = json_decode(file_get_contents("php://input"), true);
    
    if (!$data) {
        http_response_code(400);
        echo json_encode(["message" => "Invalid data"]);
        return;
    }

    try {
        $sql = "INSERT INTO farmacias (nombre, direccion, latitud, longitud, categoria, region, provincia, contacto, codigo, ip, isp, estado) 
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)";
        $stmt = $pdo->prepare($sql);
        $stmt->execute([
            $data['nombre'],
            $data['direccion'],
            $data['latitud'],
            $data['longitud'],
            $data['categoria'] ?? null,
            $data['region'] ?? null,
            $data['provincia'] ?? null,
            $data['contacto'] ?? null,
            $data['codigo'] ?? null,
            $data['ip'] ?? null,
            $data['isp'] ?? null,
            $data['estado'] ?? 'Abierta'
        ]);
        
        $new_id = $pdo->lastInsertId();
        echo json_encode(["id" => $new_id, "message" => "Pharmacy created successfully"]);
    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode(["error" => $e->getMessage()]);
    }
}

function update($id) {
    global $pdo;
    if (!$id) {
        http_response_code(400);
        echo json_encode(["message" => "ID required"]);
        return;
    }

    $data = json_decode(file_get_contents("php://input"), true);
    
    try {
        $sql = "UPDATE farmacias SET 
                nombre = ?, direccion = ?, latitud = ?, longitud = ?, 
                categoria = ?, region = ?, provincia = ?, contacto = ?, 
                codigo = ?, ip = ?, isp = ?, estado = ? 
                WHERE id = ?";
        $stmt = $pdo->prepare($sql);
        $stmt->execute([
            $data['nombre'],
            $data['direccion'],
            $data['latitud'],
            $data['longitud'],
            $data['categoria'] ?? null,
            $data['region'] ?? null,
            $data['provincia'] ?? null,
            $data['contacto'] ?? null,
            $data['codigo'] ?? null,
            $data['ip'] ?? null,
            $data['isp'] ?? null,
            $data['estado'] ?? 'Abierta',
            $id
        ]);
        
        echo json_encode(["message" => "Pharmacy updated successfully"]);
    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode(["error" => $e->getMessage()]);
    }
}

function delete($id) {
    global $pdo;
    if (!$id) {
        http_response_code(400);
        echo json_encode(["message" => "ID required"]);
        return;
    }

    try {
        $stmt = $pdo->prepare("DELETE FROM farmacias WHERE id = ?");
        $stmt->execute([$id]);
        echo json_encode(["message" => "Pharmacy deleted successfully"]);
    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode(["error" => $e->getMessage()]);
    }
}
?>

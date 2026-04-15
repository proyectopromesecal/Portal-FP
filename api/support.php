<?php
// api/support.php - Handle Support Tickets and Email Notifications
header('Content-Type: application/json');
require_once 'config.php';

$method = $_SERVER['REQUEST_METHOD'];

if ($method == 'POST') {
    create_ticket();
} else {
    echo json_encode(["message" => "Method not allowed"]);
}

function create_ticket() {
    global $pdo;
    
    // Support multipart/form-data for images
    $title = $_POST['title'] ?? '';
    $description = $_POST['description'] ?? '';
    $error_type = $_POST['error_type'] ?? '';
    $farmacia_id = $_POST['farmacia_id'] ?? '';
    
    if (empty($title) || empty($farmacia_id)) {
        http_response_code(400);
        echo json_encode(["message" => "Missing required fields"]);
        return;
    }

    try {
        // Get pharmacy details for the email
        $stmt = $pdo->prepare("SELECT * FROM farmacias WHERE id = ?");
        $stmt->execute([$farmacia_id]);
        $farmacia = $stmt->fetch();

        if (!$farmacia) {
            http_response_code(404);
            echo json_encode(["message" => "Pharmacy not found"]);
            return;
        }

        // Prepare email content
        $recipient = "mesa.hector@promesecal.gob.do"; // From .env
        $subject = "[Ticket Soporte] $title - " . $farmacia['nombre'];
        
        $html_content = "
        <div style='font-family: Arial, sans-serif; padding: 20px;'>
            <h2 style='color: #137286;'>Nuevo Caso de Soporte: $title</h2>
            <p><strong>Tipo de Error:</strong> <span style='color: #e11d48;'>$error_type</span></p>
            <p><strong>Descripción:</strong><br>$description</p>
            <hr>
            <h3>Datos Técnicos de la Farmacia</h3>
            <table style='width: 100%; border-collapse: collapse;'>
                <tr><td style='padding: 5px; border-bottom: 1px solid #eee;'><strong>Nombre:</strong></td><td style='padding: 5px; border-bottom: 1px solid #eee;'>{$farmacia['nombre']}</td></tr>
                <tr><td style='padding: 5px; border-bottom: 1px solid #eee;'><strong>Código:</strong></td><td style='padding: 5px; border-bottom: 1px solid #eee;'>{$farmacia['codigo']}</td></tr>
                <tr><td style='padding: 5px; border-bottom: 1px solid #eee;'><strong>IP:</strong></td><td style='padding: 5px; border-bottom: 1px solid #eee;'>{$farmacia['ip']}</td></tr>
                <tr><td style='padding: 5px; border-bottom: 1px solid #eee;'><strong>Contacto:</strong></td><td style='padding: 5px; border-bottom: 1px solid #eee;'>{$farmacia['contacto']}</td></tr>
            </table>
        </div>";

        // Handle attachments (Images)
        $attachments = [];
        if (isset($_FILES['images'])) {
            // Note: In a real app, you'd save these or attach them to PHPMailer
            // For now, we'll just acknowledge they were received
        }

        // Sending email via PHP mail() - Requires server configuration
        // Recommendation: Use PHPMailer for Office 365 SMTP
        $headers = "MIME-Version: 1.0" . "\r\n";
        $headers .= "Content-type:text/html;charset=UTF-8" . "\r\n";
        $headers .= "From: Sistema Gestión Farmacias <mesa.hector@promesecal.gob.do>" . "\r\n";

        // @mail($recipient, $subject, $html_content, $headers);

        echo json_encode([
            "status" => "success",
            "message" => "Ticket received. Notification email simulated.",
            "ticket_id" => $farmacia_id
        ]);

    } catch (Exception $e) {
        http_response_code(500);
        echo json_encode(["error" => $e->getMessage()]);
    }
}
?>

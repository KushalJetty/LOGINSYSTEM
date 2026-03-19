<?php
// Import MySQL database connection parameters
$host = 'localhost';
$user = 'root';
$password = '';
$database = 'loginsystem';

// Import PHP MySQLi extension for database interaction
$conn = new mysqli($host, $user, $password, $database);

// Check database connection
if ($conn->connect_error) {
    die("Connection failed: " . $conn->connect_error);
}

// Function to generate RSA key pair
function generate_rsa_key_pair() {
    // Generate RSA private key
    $private_key = openssl_pkey_new(array(
        "private_key_bits" => 2048,
        "private_key_type" => OPENSSL_KEYTYPE_RSA,
    ));

    // Get the private key
    openssl_pkey_export($private_key, $private_key_pem);

    // Get the corresponding public key
    $details = openssl_pkey_get_details($private_key);
    $public_key_pem = $details['key'];

    return array($private_key_pem, $public_key_pem);
}

// Function to save keys to database
function save_keys_to_database($user_id, $private_key_pem, $public_key_pem, $conn) {
    $sql = "INSERT INTO pkey (id, private_key, public_key) VALUES (?, ?, ?)";
    $stmt = $conn->prepare($sql);
    $stmt->bind_param("iss", $user_id, $private_key_pem, $public_key_pem);

    if ($stmt->execute() === TRUE) {
        echo "RSA key pair generated and stored in database.";
    } else {
        echo "Error: " . $sql . "<br>" . $conn->error;
    }

    $stmt->close();
}

// Function to generate and store keys
function generate_and_store_keys($conn) {
    // Generate RSA key pair
    list($private_key_pem, $public_key_pem) = generate_rsa_key_pair();

    // Fetch user ID from somewhere (e.g., user input or from authentication)
    $user_id = $_GET['uid'];// Replace with the actual user ID

    // Store keys in MySQL database along with user ID
    save_keys_to_database($user_id, $private_key_pem, $public_key_pem, $conn);
}

// Check if form is submitted
if (isset($_POST['generate'])) {
    generate_and_store_keys($conn);
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>RSA Key Pair Generator</title>
</head>
<body>
    <h2>RSA Key Pair Generator</h2>
    <form method="post">
        <button type="submit" name="generate">Generate RSA Key Pair</button>
    </form>
</body>
</html>

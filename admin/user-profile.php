<?php
session_start();
include_once('../includes/config.php');

// Check if the user is logged in
if (strlen($_SESSION['adminid'] == 0)) {
    header('location:logout.php');
} else {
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
    function generate_rsa_key_pair()
    {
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
    function save_keys_to_database($user_id, $private_key_pem, $public_key_pem, $conn)
    {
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
    function generate_and_store_keys($user_id, $conn)
    {
        // Generate RSA key pair
        list($private_key_pem, $public_key_pem) = generate_rsa_key_pair();

        // Store keys in MySQL database along with user ID
        save_keys_to_database($user_id, $private_key_pem, $public_key_pem, $conn);
    }

    // Check if form is submitted
    if (isset($_POST['generate'])) {
        $userid = $_GET['uid']; // Replace with the actual user ID
        generate_and_store_keys($userid, $conn);
    }
}
?>
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="utf-8" />
    <meta http-equiv="X-UA-Compatible" content="IE=edge" />
    <meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no" />
    <meta name="description" content="" />
    <meta name="author" content="" />
    <title>User Profile | Registration and Login System</title>
    <link href="https://cdn.jsdelivr.net/npm/simple-datatables@latest/dist/style.css" rel="stylesheet" />
    <link href="../css/styles.css" rel="stylesheet" />
    <script src="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.3/js/all.min.js" crossorigin="anonymous"></script>
</head>

<body class="sb-nav-fixed">
    <?php include_once('includes/navbar.php'); ?>
    <div id="layoutSidenav">
        <?php include_once('includes/sidebar.php'); ?>
        <div id="layoutSidenav_content">
            <main>
                <div class="container-fluid px-4">
                    <?php
                    $userid = $_GET['uid'];
                    $query = mysqli_query($con, "select * from users where id='$userid'");
                    while ($result = mysqli_fetch_array($query)) { ?>
                        <h1 class="mt-4"><?php echo $result['fname']; ?>'s Profile</h1>
                        <div class="card mb-4">
                            <div class="card-body">
                                <a href="edit-profile.php?uid=<?php echo $result['id']; ?>">Edit</a>
                                <table class="table table-bordered">
                                    <tr>
                                        <th>First Name</th>
                                        <td><?php echo $result['fname']; ?></td>
                                    </tr>
                                    <tr>
                                        <th>Last Name</th>
                                        <td><?php echo $result['lname']; ?></td>
                                    </tr>
                                    <tr>
                                        <th>Email</th>
                                        <td colspan="3"><?php echo $result['email']; ?></td>
                                    </tr>
                                    <tr>
                                        <th>Private and public key</th>
                                        <td colspan="3">
                                            <form method="post">
                                                <button type="submit" name="generate">Generate RSA Key Pair</button>
                                            </form>
                                        </td>
                                    </tr>
                                    <tr>
                                        <th>Reg. Date</th>
                                        <td colspan="3"><?php echo $result['posting_date']; ?></td>
                                    </tr>
                                </table>
                            </div>
                        </div>
                    <?php } ?>
                </div>
            </main>
        </div>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.1.0/dist/js/bootstrap.bundle.min.js" crossorigin="anonymous"></script>
    <script src="../js/scripts.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/2.8.0/Chart.min.js" crossorigin="anonymous"></script>
    <script src="https://cdn.jsdelivr.net/npm/simple-datatables@latest" crossorigin="anonymous"></script>
    <script src="../js/datatables-simple-demo.js"></script>
</body>

</html>

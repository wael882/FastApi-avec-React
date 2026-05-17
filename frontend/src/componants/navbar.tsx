import { Link } from "react-router-dom";

function Navbar() {
  return (
    <>
      <nav>
        <Link to="/dashboard">Home</Link>
        <Link to="/dashboard/profil">Profil</Link>
      </nav>
    </>
  );
}

export default Navbar;

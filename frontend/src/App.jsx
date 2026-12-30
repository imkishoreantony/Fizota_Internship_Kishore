import { useEffect } from "react";
import { Link, Route, Routes, useLocation } from "react-router-dom";
import { RequireLogin } from "./auth";
import Header from "./components/Header";
import CityPackages from "./pages/CityPackages";
import Home from "./pages/Home";
import Login from "./pages/Login";
import PackageForm from "./pages/PackageForm";
import Register from "./pages/Register";

export default function App() {
  const { pathname } = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);

  return (
    <>
      <Header />
      <main className="container">
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/packages/:cityName" element={<CityPackages />} />
          <Route path="/login" element={<Login />} />
          <Route path="/register" element={<Register />} />
          <Route
            path="/add-package"
            element={<RequireLogin><PackageForm key="new" /></RequireLogin>}
          />
          <Route
            path="/packages/:cityName/:packageId/edit"
            element={<RequireLogin><PackageForm key="edit" /></RequireLogin>}
          />
          <Route
            path="*"
            element={<p className="notice">This page does not exist. <Link to="/">Go to the home page</Link></p>}
          />
        </Routes>
      </main>
    </>
  );
}

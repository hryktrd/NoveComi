import { Outlet, Link, useLocation } from "react-router-dom";
import styles from "./Layout.module.css";

export default function Layout() {
  const loc = useLocation();
  return (
    <div className={styles.root}>
      <header className={styles.header}>
        <Link to="/" className={styles.logo}>
          <span className={styles.logoN}>N</span>oveComi
        </Link>
        <nav className={styles.nav}>
          <Link to="/" className={loc.pathname === "/" ? styles.active : ""}>
            プロジェクト
          </Link>
        </nav>
      </header>
      <main className={styles.main}>
        <Outlet />
      </main>
    </div>
  );
}

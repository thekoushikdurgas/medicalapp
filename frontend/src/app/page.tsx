import Link from "next/link";

export default function HomePage() {
  return <main className="page-shell">
    <header className="topbar"><Link className="brand" href="/">Pharmacy <span>Fantasy</span></Link><Link className="button button-primary" href="/login">Sign in</Link></header>
    <section className="hero">
      <p className="eyebrow">B2B PHARMACEUTICAL DISTRIBUTION</p>
      <h1>Wholesale pharmacy operations, <span>connected.</span></h1>
      <p className="hero-copy">A single operating workspace for medicine catalogue, verified retail orders, warehouse inventory, FEFO fulfilment and delivery operations.</p>
      <div className="hero-actions"><Link className="button button-primary" href="/login">Open workspace</Link><a className="button button-secondary" href="#capabilities">Explore capabilities</a></div>
      <div className="hero-note"><span className="status-dot"/> Designed for continuous ordering and controlled fulfilment</div>
    </section>
    <section id="capabilities" className="capabilities"><div><p className="eyebrow">CORE WORKFLOWS</p><h2>From inward stock to pharmacy counter.</h2></div><div className="feature-grid">
      {[["01","Verified access","Retail pharmacy onboarding and role-based permissions."],["02","Medicine catalogue","Search by brand, composition, manufacturer and pack size."],["03","Warehouse control","Batch traceability, expiry monitoring and FEFO allocation."],["04","Order fulfilment","Picking, packing, challans and delivery proof."],["05","Financial records","GST-configured invoices, payments, advances and ledgers."],["06","Operational visibility","Dashboards and reports for authorised teams."]].map(([n,t,d])=><article className="feature-card" key={n}><span>{n}</span><h3>{t}</h3><p>{d}</p></article>)}
    </div></section>
    <footer>Pharmacy Fantasy · Durgapur, West Bengal · Internal V1 foundation</footer>
  </main>;
}

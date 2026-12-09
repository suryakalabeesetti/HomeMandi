export default function About() {
  return (
    <div className="container section" style={{ maxWidth: 820 }}>
      <h2>About Home Mandi</h2>
      <p className="muted">
        Home Mandi connects customers with restaurants serving authentic mandi and other delicious food, while
        introducing a sustainable, reusable steel thali dining experience across the city. This build is a demo
        showcasing fictional restaurants to illustrate the platform to prospective restaurant partners.
      </p>

      <h3 className="mt-16">Royal Dining - Smart Return</h3>
      <p className="muted">
        Instead of disposable packaging, every Home Mandi order is served in a premium reusable steel thali. You pay
        a small refundable deposit at checkout; once you're done, simply request a return from your account, our
        restaurant partner collects and verifies the thali, and your eligible deposit is refunded.
      </p>
      <div className="grid mt-16" style={{ gridTemplateColumns: 'repeat(auto-fit, minmax(200px,1fr))' }}>
        {[
          ['Issued', 'Thali is issued with your order and a deposit is charged.'],
          ['Return Requested', 'You request a pickup from your account once you are done.'],
          ['Collected & Verified', 'Our partner collects and verifies the returned thali(s).'],
          ['Refunded', 'Your eligible deposit is refunded to your Home Mandi account.'],
        ].map(([t, d]) => (
          <div className="card" key={t}><h4>{t}</h4><p className="muted" style={{ fontSize: 13 }}>{d}</p></div>
        ))}
      </div>

      <h3 className="mt-16">A note on this demo</h3>
      <p className="muted" style={{ fontSize: 13.5 }}>
        All restaurants, menus, ratings and reviews shown here are fictional demo data created to showcase the
        platform. Payments are processed through a simulated demo provider - no real money is transferred.
      </p>
    </div>
  )
}

<?php
/**
 * Template Name: Privacy Policy
 * Assigned to: /privacy/ page
 */
get_header(); ?>

<style>
.legal-content h2 { font-family: 'Inter', sans-serif; font-size: 1.25rem; font-weight: 700; color: #1C1C1A; margin: 2rem 0 .5rem; }
.legal-content h3 { font-family: 'Inter', sans-serif; font-size: 1rem; font-weight: 600; color: #1C1C1A; margin: 1.25rem 0 .4rem; }
.legal-content p, .legal-content li { font-size: .975rem; line-height: 1.75; color: #3a3a38; }
.legal-content ul { padding-left: 1.5rem; margin: .5rem 0 1rem; }
.legal-content a { color: #FF5A1F; }
.breadcrumbs__list { list-style: none; display: flex; flex-wrap: wrap; gap: .25rem .5rem; padding: 0; margin: 0 0 1rem; }
.breadcrumbs__item { display: flex; align-items: center; font-size: .875rem; }
.breadcrumbs__sep { margin-left: .5rem; opacity: .5; }
</style>

<main class="site-main" id="main">
  <div class="page-hero page-hero--simple" style="background:#1C1C1A;padding:2.5rem 0 2rem;">
    <div class="container">
      <?php revforge_breadcrumbs(); ?>
      <h1 class="page-hero__title" style="color:#fff;margin-bottom:.5rem;">Privacy Policy</h1>
      <p class="page-hero__sub" style="color:rgba(255,255,255,.6);margin:0;">Last Updated: December 22, 2026</p>
    </div>
  </div>

  <div class="container page-content legal-content" style="max-width:800px;padding-top:3rem;padding-bottom:4rem;">

    <p>This Privacy Policy explains how Grittie ("Grittie," "we," "our," "us") collects, uses, shares, and protects information about you when you use our website at <strong>grittie.io</strong> and web application at <strong>app.grittie.io</strong> (collectively, the "Service").</p>

    <h2>1. Who We Are</h2>
    <p>Grittie provides AI-powered Google Ads management tools for small and mid-size businesses, including automated campaign optimization and AI-generated ad creatives. We are based at 770 L Street, Sacramento, CA 95814, USA.</p>

    <h2>2. Information We Collect</h2>
    <h3>Information you provide directly</h3>
    <ul>
      <li><strong>Account information:</strong> Name, email address, password, business name, and phone number when you register.</li>
      <li><strong>Billing information:</strong> Payment card details processed securely via Stripe. We do not store raw card numbers.</li>
      <li><strong>Business information:</strong> Industry, location, monthly ad spend, and other details you provide to configure the Service.</li>
      <li><strong>Communications:</strong> Messages you send to our support team, survey responses, and feedback.</li>
    </ul>
    <h3>Information collected automatically</h3>
    <ul>
      <li><strong>Usage data:</strong> Pages viewed, features used, clicks, session duration, and in-app actions.</li>
      <li><strong>Device and browser data:</strong> IP address, browser type and version, operating system, and referring URL.</li>
      <li><strong>Log data:</strong> Server access logs, errors, and API request details.</li>
    </ul>
    <h3>Information from third-party integrations</h3>
    <ul>
      <li><strong>Google Ads:</strong> Campaign structure, keywords, bids, impressions, clicks, conversions, and spend for accounts you connect.</li>
      <li><strong>Google Analytics and Search Console:</strong> Website traffic and page performance data for properties you connect.</li>
      <li><strong>Meta (Facebook/Instagram):</strong> Ad account data and performance metrics for accounts you connect.</li>
      <li><strong>CRM integrations:</strong> Lead and customer data from connected CRM systems (e.g., ServiceTitan, Housecall Pro), limited to what is necessary to operate the integration.</li>
    </ul>

    <h2>3. How We Use Your Information</h2>
    <ul>
      <li><strong>Provide and operate the Service:</strong> Process your account, deliver features, and run automated optimizations on enabled accounts.</li>
      <li><strong>Personalize your experience:</strong> Tailor recommendations, dashboards, and alerts to your campaign data.</li>
      <li><strong>Process payments:</strong> Charge your subscription, handle billing changes, and issue refunds.</li>
      <li><strong>Communicate with you:</strong> Send transactional emails (account alerts, weekly reports, billing receipts) and — with your consent — marketing communications. You may opt out of marketing emails at any time.</li>
      <li><strong>Improve the Service:</strong> Analyze aggregate usage patterns to develop new features and improve performance. We do not use individual campaign data to train AI models shared across users.</li>
      <li><strong>Prevent fraud and ensure security:</strong> Monitor for suspicious activity and enforce our Terms of Service.</li>
      <li><strong>Comply with legal obligations:</strong> Respond to lawful requests and satisfy applicable legal requirements.</li>
    </ul>

    <h2>4. AI Processing of Campaign Data</h2>
    <p>Our AI tools process your campaign data to generate optimization recommendations and, on paid plans, to take automated actions in your connected advertising accounts.</p>
    <ul>
      <li><strong>Data processed:</strong> AI analysis covers campaign metrics (impressions, clicks, conversions, spend, bids), keyword performance, ad copy performance, and search term reports.</li>
      <li><strong>Purpose:</strong> AI processing is used solely to operate the Service for your account. Your campaign data is not used to train shared AI models or made available to other Grittie users.</li>
      <li><strong>Third-party AI providers:</strong> Some features (including ad copy and image generation) are powered by third-party AI services, including Anthropic (Claude) and AI image generation APIs. We send only the minimum data necessary for each feature.</li>
      <li><strong>Human review (AI + Human plan):</strong> Your assigned Grittie channel expert may review AI-generated recommendations and campaign performance. Expert access is governed by our confidentiality agreements.</li>
    </ul>

    <h2>5. Sharing of Information</h2>
    <p>We do <strong>not sell your personal information</strong>. We may share limited information as follows:</p>
    <ul>
      <li><strong>Service providers:</strong> Hosting, payment processing (Stripe), email delivery, analytics (Google Analytics 4), and AI services. These providers process data only as instructed.</li>
      <li><strong>At your direction:</strong> When you connect a third-party integration, you direct us to share access with that platform.</li>
      <li><strong>Legal requirements:</strong> We may disclose information if required by law, court order, or to protect the rights and safety of Grittie, our users, or others.</li>
      <li><strong>Business transfers:</strong> If Grittie is involved in a merger or acquisition, your information may be transferred. We will notify you before any such transfer.</li>
    </ul>

    <h2>6. Cookies and Tracking</h2>
    <ul>
      <li><strong>Essential cookies:</strong> Required for the Service to function (session management, authentication). These cannot be disabled.</li>
      <li><strong>Analytics cookies:</strong> Google Analytics 4 to understand how visitors use our website. Analytics data is aggregated.</li>
      <li><strong>Preference cookies:</strong> Remember your settings within the Service.</li>
    </ul>
    <p>You can control cookies through your browser settings. Disabling non-essential cookies will not impair core Service functionality.</p>

    <h2>7. Data Retention</h2>
    <p>We retain your account and campaign data for as long as your account is active. If you cancel, we retain data for 90 days to allow reactivation, then delete it from production systems. Billing records are retained for 7 years as required by law. You may request earlier deletion by emailing <a href="mailto:hi@grittie.io">hi@grittie.io</a>.</p>

    <h2>8. Security</h2>
    <p>We implement HTTPS encryption for data in transit, encryption of sensitive credentials at rest, and access controls limiting employee access to customer data. No internet transmission is 100% secure. If you believe your account has been compromised, contact <a href="mailto:cs@grittie.io">cs@grittie.io</a> immediately.</p>

    <h2>9. Your Rights</h2>
    <p>Depending on your location, you may have the right to:</p>
    <ul>
      <li><strong>Access:</strong> Request a copy of the personal information we hold about you.</li>
      <li><strong>Correction:</strong> Request correction of inaccurate information.</li>
      <li><strong>Deletion:</strong> Request deletion of your personal information, subject to legal retention requirements.</li>
      <li><strong>Portability:</strong> Request your data in a machine-readable format.</li>
      <li><strong>Opt-out:</strong> Opt out of marketing emails at any time using the unsubscribe link.</li>
    </ul>
    <p><strong>California residents (CCPA):</strong> You have the right to know what personal information we collect and to opt out of its sale — we do not sell personal information.</p>
    <p><strong>EU/EEA residents (GDPR):</strong> Our legal basis for processing is typically contract performance or legitimate interests. You have the right to lodge a complaint with your local data protection authority.</p>
    <p>To exercise any of these rights, email <a href="mailto:hi@grittie.io">hi@grittie.io</a>. We will respond within 30 days.</p>

    <h2>10. Children's Privacy</h2>
    <p>The Service is not directed to children under 13 (or 16 in the EU/EEA). We do not knowingly collect data from minors. If you believe we have inadvertently collected such information, contact us and we will delete it promptly.</p>

    <h2>11. International Data Transfers</h2>
    <p>Grittie is based in the United States. If you use the Service from outside the U.S., your information may be transferred to and processed in the U.S. Where required by law (such as GDPR), we use Standard Contractual Clauses for transfers from the EU/EEA.</p>

    <h2>12. Changes to This Policy</h2>
    <p>We may update this Privacy Policy. If we make material changes, we will notify you by email at least 14 days before the changes take effect. The "Last Updated" date at the top reflects the most recent revision.</p>

    <h2>13. Contact Us</h2>
    <p>
      <strong>Grittie</strong><br>
      770 L Street, Sacramento, CA 95814<br>
      Privacy inquiries: <a href="mailto:hi@grittie.io">hi@grittie.io</a><br>
      Customer support: <a href="mailto:cs@grittie.io">cs@grittie.io</a>
    </p>

  </div>
</main>

<?php get_footer();

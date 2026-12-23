<?php
/**
 * Template Name: Terms of Service
 * Assigned to: /terms/ page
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
      <h1 class="page-hero__title" style="color:#fff;margin-bottom:.5rem;">Terms of Service</h1>
      <p class="page-hero__sub" style="color:rgba(255,255,255,.6);margin:0;">Last Updated: December 22, 2026</p>
    </div>
  </div>

  <div class="container page-content legal-content" style="max-width:800px;padding-top:3rem;padding-bottom:4rem;">

    <p>By accessing or using any service provided by Grittie ("Grittie," "we," "our," "us"), including our web application at <strong>app.grittie.io</strong> and our website at <strong>grittie.io</strong>, you agree to be legally bound by these Terms of Service. If you are using the Service on behalf of a business, you represent that you have authority to bind that entity.</p>

    <h2>1. Eligibility</h2>
    <p>You must be at least 18 years old and legally capable of entering into a binding contract. By using the Service, you represent that you meet these requirements.</p>

    <h2>2. Subscription Plans and Included Features</h2>
    <p>Grittie offers the following subscription tiers. Features are subject to change with notice; material reductions in a paid plan's features will not take effect until your next billing cycle.</p>

    <h3>Free Plan — $0/month</h3>
    <p>Read-only access. No credit card required. Available indefinitely.</p>
    <ul>
      <li>Connect your Google Ads account in read-only mode</li>
      <li>Campaign health score and automated audit findings</li>
      <li>Performance dashboard with 30-day data history</li>
      <li>GCLID conversion capture script</li>
      <li>1 user seat</li>
    </ul>
    <p><em>The Free plan does not include any automated campaign changes, AI optimizations, or creative generation. All changes to your Google Ads account are made solely by you.</em></p>

    <h3>AI Only — $7/month</h3>
    <p>Full AI automation managed entirely by you through the platform. No Grittie team involvement.</p>
    <ul>
      <li>Everything in Free</li>
      <li>AI bid optimization — daily automatic bid adjustments based on performance signals</li>
      <li>Keyword waste detection and automatic negative keyword management</li>
      <li>Dayparting — automated ad scheduling based on historical conversion windows</li>
      <li>RSA ad copy suggestions and auto-promotion of top-performing variants</li>
      <li>Weekly plain-language performance report delivered by email</li>
      <li>2 user seats and unlimited data history</li>
    </ul>
    <p><em>On the AI Only plan, all AI actions are performed automatically based on your campaign data. You retain full control and can pause or override any action type at any time from your account settings. Grittie personnel do not review, intervene in, or manage your campaigns.</em></p>

    <h3>AI Creative — $17/month</h3>
    <p>All AI Only features plus AI-generated ad images and social creatives.</p>
    <ul>
      <li>Everything in AI Only</li>
      <li>AI-generated ad images for Facebook, Instagram, and Google Display campaigns</li>
      <li>AI-generated social post images and captions</li>
      <li>Up to 3 creative variations per active campaign per month</li>
      <li>Monthly creative refresh cycle</li>
      <li>Pixar story arc copy generation for ads</li>
      <li>Up to 100 AI-generated images per month included</li>
    </ul>
    <p><em>AI-generated images are provided for your review before any campaign use. You retain full rights to images generated for your account. Grittie does not guarantee any specific creative style, resolution, or platform acceptance. AI Creative does not include Grittie personnel involvement in your campaigns.</em></p>

    <h3>AI + Human — Custom pricing</h3>
    <p>AI tools paired with a dedicated Grittie channel expert who evaluates and improves your campaigns.</p>
    <ul>
      <li>Everything in AI Creative</li>
      <li>Dedicated Grittie channel expert assigned to your account</li>
      <li>Expert evaluation and improvement of campaign structure, targeting, and creative</li>
      <li>Monthly strategy review call</li>
      <li>Campaign restructuring as needed</li>
      <li>Priority support with same-day response</li>
      <li>Unlimited user seats</li>
    </ul>
    <p><em>On the AI + Human plan, your assigned channel expert may make recommendations and implement approved changes on your behalf. Expert availability is subject to business hours. Grittie does not guarantee specific ad performance outcomes or lead volumes.</em></p>

    <p>Each subscription covers one business location (one connected Google Ads account). Volume discounts for three or more locations are available — contact <a href="mailto:hi@grittie.io">hi@grittie.io</a>.</p>

    <h2>3. Payments and Subscriptions</h2>
    <ul>
      <li>Paid plans are billed in advance, monthly or annually, via Stripe. All prices are in USD.</li>
      <li>Your subscription renews automatically at the end of each billing period unless you cancel.</li>
      <li>You may cancel at any time from your billing settings. Cancellation takes effect at the end of your current paid period — you retain access until then.</li>
      <li>We offer a <strong>30-day money-back guarantee</strong> on your first payment. Contact <a href="mailto:hi@grittie.io">hi@grittie.io</a> within 30 days of your first charge for a full refund, no questions asked.</li>
      <li>After 30 days, subscription payments are non-refundable except as required by applicable law.</li>
      <li>If a payment fails, we will retry the charge. If payment remains unresolved, your account may be downgraded to the Free plan.</li>
      <li>We reserve the right to change pricing with 30 days' notice to active subscribers. Price changes take effect at the start of your next billing cycle.</li>
    </ul>

    <h2>4. Lifetime Access Plans</h2>
    <ul>
      <li><strong>Included features:</strong> All features and tools available in the Grittie platform at the time of purchase, plus all new features launched through <strong>December 31, 2026</strong>, are included at no additional charge.</li>
      <li><strong>Post-2026 features:</strong> Features launched after December 31, 2026 may require a separate subscription or upgrade. Lifetime Access customers are never required to purchase post-2026 additions — your existing access remains fully functional.</li>
      <li><strong>Platform continuity:</strong> Lifetime Access entitles you to ongoing use of the platform for as long as Grittie operates the Service.</li>
      <li><strong>Refund policy:</strong> Lifetime Access purchases are eligible for a full refund within 30 days. After 30 days, all sales are final.</li>
      <li><strong>Account scope:</strong> The Single-Location plan ($499) covers one connected Google Ads account. The Multi-Location plan ($999) covers multiple locations. Plans are non-transferable.</li>
    </ul>

    <h2>5. AI Tools and Automated Actions</h2>
    <p>By enabling automation, you authorize Grittie to take the specific action categories you have enabled on your behalf.</p>
    <ul>
      <li><strong>Your control:</strong> You can enable or disable any automated action category at any time from your account settings.</li>
      <li><strong>Audit log:</strong> Every automated action taken by Grittie's AI is logged with a timestamp, action type, and before/after values.</li>
      <li><strong>No guaranteed results:</strong> Grittie does not guarantee specific outcomes, including reductions in cost per lead, increases in lead volume, or improvements to Quality Score. Advertising performance depends on many factors outside our control.</li>
      <li><strong>AI-generated content:</strong> On the AI Creative plan, AI-generated images and copy are suggestions for your review. You are responsible for ensuring all content complies with platform policies and applicable law.</li>
      <li><strong>Token usage limits:</strong> AI features are subject to monthly usage limits based on your plan. We reserve the right to throttle AI feature usage if it exceeds plan limits.</li>
    </ul>

    <h2>6. Integrations and Third-Party Services</h2>
    <ul>
      <li>By connecting a third-party service, you grant Grittie permission to access and, where automation is enabled, modify data in that service on your behalf, solely to provide the Service.</li>
      <li>We are not responsible for the availability, accuracy, or actions of third-party services.</li>
      <li>You are responsible for ensuring you have the right to connect any third-party account to Grittie.</li>
    </ul>

    <h2>7. Intellectual Property</h2>
    <p>Grittie owns all rights to the Service, including all software, algorithms, and designs. You retain ownership of your content (campaign data, creative assets, business information) and grant Grittie a limited license to process that content solely to provide the Service. We do not use your campaign data to train AI models or share it with other users.</p>

    <h2>8. Acceptable Use</h2>
    <p>You agree not to use the Service for any unlawful purpose, attempt to reverse engineer our proprietary algorithms, use automated tools to scrape or bulk-access the Service, share account credentials outside your organization, or interfere with the integrity of the Service.</p>

    <h2>9. Termination</h2>
    <p>You may cancel your account at any time. We may suspend or terminate your account if you violate these Terms or fail to pay amounts owed. Upon termination, your right to use the Service ends. We retain your data for 90 days after termination before deletion.</p>

    <h2>10. Disclaimers</h2>
    <p>THE SERVICE IS PROVIDED "AS IS" WITHOUT WARRANTIES OF ANY KIND. WE DO NOT WARRANT THAT THE SERVICE WILL BE UNINTERRUPTED OR ERROR-FREE, AND WE DO NOT GUARANTEE ANY ADVERTISING RESULTS, LEADS, REVENUE, OR RETURN ON AD SPEND.</p>

    <h2>11. Limitation of Liability</h2>
    <p>TO THE MAXIMUM EXTENT PERMITTED BY LAW, GRITTIE'S TOTAL LIABILITY FOR ANY CLAIMS ARISING FROM THESE TERMS SHALL NOT EXCEED THE AMOUNT YOU PAID TO GRITTIE IN THE TWELVE (12) MONTHS PRECEDING THE CLAIM. GRITTIE IS NOT LIABLE FOR INDIRECT, INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES.</p>

    <h2>12. Governing Law</h2>
    <p>These Terms are governed by the laws of the State of California. Disputes shall be resolved in the state or federal courts in Sacramento County, California. Before initiating legal action, contact us at <a href="mailto:hi@grittie.io">hi@grittie.io</a> and allow 30 days to resolve the dispute informally.</p>

    <h2>13. Changes to These Terms</h2>
    <p>We may update these Terms. If we make material changes, we will notify you by email at least 14 days before the changes take effect. Continued use of the Service after the effective date constitutes acceptance of the revised Terms.</p>

    <h2>14. Contact Us</h2>
    <p>
      <strong>Grittie</strong><br>
      770 L Street, Sacramento, CA 95814<br>
      Email: <a href="mailto:hi@grittie.io">hi@grittie.io</a><br>
      Support: <a href="mailto:cs@grittie.io">cs@grittie.io</a>
    </p>

  </div>
</main>

<?php get_footer();

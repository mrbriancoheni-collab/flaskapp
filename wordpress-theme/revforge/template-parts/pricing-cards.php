<section class="pricing-plans" id="pricing">
  <div class="container">

    <div class="section-header">
      <span class="section-eyebrow">Pricing</span>
      <h2>Pick your pilot.</h2>
      <p>AI handles the heavy lifting. You choose how much human expertise to add.</p>
    </div>

    <div class="pricing-plans__grid">

      <!-- AI Only -->
      <div class="plan-card">
        <div class="plan-card__label">AI Only</div>
        <div class="plan-card__price">
          <span class="plan-card__dollar">$</span>
          <span class="plan-card__amount">7</span>
          <span class="plan-card__period">/mo</span>
        </div>
        <div class="plan-card__tagline">Your ads on autopilot — no guesswork, no agencies.</div>
        <div class="plan-card__divider"></div>
        <ul class="plan-card__features">
          <li>AI bid optimization 24/7</li>
          <li>Negative keyword automation</li>
          <li>RSA ad copy generator</li>
          <li>Budget optimizer</li>
          <li>Lead tracking dashboard</li>
          <li>14-day free trial</li>
        </ul>
        <a href="<?php echo esc_url( revforge_app_url() . 'register?plan=ai' ); ?>" class="btn-plan btn-plan--outline">Start Free &rarr;</a>
      </div>

      <!-- AI + Human (featured) -->
      <div class="plan-card plan-card--featured">
        <div class="plan-card__badge">Best Results</div>
        <div class="plan-card__label">AI + Human</div>
        <div class="plan-card__price">
          <span class="plan-card__dollar">$</span>
          <span class="plan-card__amount">250</span>
          <span class="plan-card__period">/mo</span>
        </div>
        <div class="plan-card__tagline">AI does the work. A real Google Ads expert checks every move.</div>
        <div class="plan-card__divider"></div>
        <ul class="plan-card__features">
          <li>Everything in AI Only</li>
          <li>Dedicated human strategist</li>
          <li>Weekly account reviews</li>
          <li>Campaign buildouts &amp; restructures</li>
          <li>Priority Slack support</li>
          <li>Conversion tracking setup</li>
        </ul>
        <a href="<?php echo esc_url( revforge_app_url() . 'register?plan=human' ); ?>" class="btn-plan btn-plan--primary">Get Started &rarr;</a>
      </div>

    </div>

    <p class="pricing-footnote">No contracts. Cancel anytime. 14-day free trial on all plans.</p>

  </div>
</section>

<?php
/**
 * Template Name: Features Page
 */

add_filter( 'revforge_howto_schema_steps', function() {
    return [
        [ 'name' => 'Connect your Google Ads account', 'text' => 'Sign up for Grittie and connect your Google Ads account via secure OAuth. Grittie imports your campaigns, ad groups, and keywords automatically.' ],
        [ 'name' => 'Review AI recommendations in the Action Queue', 'text' => 'Grittie\'s AI analyzes your account and surfaces bid adjustments, negative keywords, and budget optimizations. Approve actions with one click.' ],
        [ 'name' => 'Generate high-quality ad copy with the RSA Generator', 'text' => 'Enter your trade, city, and selling points. Grittie generates Google-compliant headlines and descriptions in seconds, with quality scoring tips.' ],
        [ 'name' => 'Block wasted spend with the Negative Keyword Engine', 'text' => 'Grittie mines your search term reports, identifies wasteful queries, and adds negative keywords automatically — saving hundreds every month.' ],
        [ 'name' => 'Monitor leads and cost-per-lead', 'text' => 'The Lead Tracking dashboard shows exactly which keywords, ads, and campaigns generate phone calls and form submissions, so you know your true cost per job booked.' ],
    ];
} );

get_header(); ?>

<main id="main">

<!-- ░░░░░░░░░░░░░  HERO  ░░░░░░░░░░░░░ -->
<section class="f-hero">
  <div class="container">
    <div class="f-hero__kicker">Platform Features</div>
    <h1 class="f-hero__h1">Every tool a&nbsp;trade contractor<br>needs to&nbsp;win on&nbsp;Google.</h1>
    <p class="f-hero__sub">AI automation, smart budgeting, and lead tracking —<br>built for the trades, not for agencies.</p>
    <div class="f-hero__btns">
      <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="btn-orange">Start Free Trial &rarr;</a>
      <a href="<?php echo esc_url( home_url( '/pricing/' ) ); ?>" class="btn-ghost-white">See Pricing</a>
    </div>
  </div>
  <div class="f-hero__scroll-cue" aria-hidden="true">
    <svg width="20" height="20" viewBox="0 0 20 20" fill="none"><path d="M5 8l5 5 5-5" stroke="rgba(255,255,255,.4)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>
  </div>
</section>

<!-- ░░░░░░░░░░░░░  STATS  ░░░░░░░░░░░░░ -->
<section class="f-stats">
  <div class="container">
    <div class="f-stats__row">
      <div class="f-stats__cell">
        <div class="f-stats__num">1,200+</div>
        <div class="f-stats__label">Active contractors</div>
      </div>
      <div class="f-stats__divider" aria-hidden="true"></div>
      <div class="f-stats__cell">
        <div class="f-stats__num">$2.1M</div>
        <div class="f-stats__label">Wasted spend saved</div>
      </div>
      <div class="f-stats__divider" aria-hidden="true"></div>
      <div class="f-stats__cell">
        <div class="f-stats__num">84</div>
        <div class="f-stats__label">Avg. leads/mo</div>
      </div>
      <div class="f-stats__divider" aria-hidden="true"></div>
      <div class="f-stats__cell">
        <div class="f-stats__num">14-day</div>
        <div class="f-stats__label">Free trial</div>
      </div>
    </div>
  </div>
</section>

<!-- ░░░░░░░░░░░░░  F1 — AI AUTOPILOT  ░░░░░░░░░░░░░ -->
<section class="f-row">
  <div class="container">
    <div class="f-row__inner">

      <div class="f-row__copy">
        <div class="f-row__step">01</div>
        <div class="f-row__kicker">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
          AI Autopilot
        </div>
        <h2>Google Ads that run while you run your business.</h2>
        <p>Grittie monitors your campaigns 24/7 — adjusting bids, pausing underperformers, surfacing wasted spend before it compounds.</p>
        <ul class="f-row__bullets">
          <li>Automatic bid adjustments by time, device, and location</li>
          <li>Anomaly detection flags unusual spend within hours</li>
          <li>Weekly action queue with one-click approvals</li>
          <li>You stay in control — nothing executes without your sign-off</li>
        </ul>
      </div>

      <div class="f-row__visual">
        <div class="f-mock f-mock--queue">
          <div class="f-mock__chrome">
            <div class="f-mock__dots-wrap">
              <span class="f-mock__dot f-mock__dot--r"></span>
              <span class="f-mock__dot f-mock__dot--y"></span>
              <span class="f-mock__dot f-mock__dot--g"></span>
            </div>
            <span class="f-mock__chrome-label">AI Action Queue &middot; This Week</span>
          </div>
          <div class="f-mock__body">
            <div class="f-queue-item">
              <div class="f-queue-item__left">
                <div class="f-queue-badge f-queue-badge--save">SAVE</div>
                <div>
                  <div class="f-queue-item__title">Reduce bid — "emergency plumber" +12%</div>
                  <div class="f-queue-item__meta">Mobile &middot; Phoenix &middot; Overbidding 34%</div>
                </div>
              </div>
              <div class="f-queue-item__right">
                <div class="f-queue-item__impact">$340/mo</div>
                <div class="f-queue-actions">
                  <button class="f-btn-approve" aria-label="Approve">✓</button>
                  <button class="f-btn-skip" aria-label="Skip">✕</button>
                </div>
              </div>
            </div>
            <div class="f-queue-item">
              <div class="f-queue-item__left">
                <div class="f-queue-badge f-queue-badge--pause">PAUSE</div>
                <div>
                  <div class="f-queue-item__title">Pause ad group — "furnace repair cheap"</div>
                  <div class="f-queue-item__meta">CTR 0.4% &middot; Conv. 0.2% &middot; Budget drain</div>
                </div>
              </div>
              <div class="f-queue-item__right">
                <div class="f-queue-item__impact">+8% CTR</div>
                <div class="f-queue-actions">
                  <button class="f-btn-approve" aria-label="Approve">✓</button>
                  <button class="f-btn-skip" aria-label="Skip">✕</button>
                </div>
              </div>
            </div>
            <div class="f-queue-item f-queue-item--done">
              <div class="f-queue-item__left">
                <div class="f-queue-badge f-queue-badge--done">DONE</div>
                <div>
                  <div class="f-queue-item__title">Added 14 negative keywords</div>
                  <div class="f-queue-item__meta">Approved 2 days ago &middot; Saved $62 so far</div>
                </div>
              </div>
              <div class="f-queue-item__right">
                <div class="f-queue-item__impact f-queue-item__impact--done">$180/mo</div>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</section>

<!-- ░░░░░░░░░░░░░  F2 — RSA GENERATOR  ░░░░░░░░░░░░░ -->
<section class="f-row f-row--flip f-row--charcoal">
  <div class="container">
    <div class="f-row__inner">

      <div class="f-row__copy f-row__copy--light">
        <div class="f-row__step f-row__step--light">02</div>
        <div class="f-row__kicker f-row__kicker--light">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
          Ad Copy Generator
        </div>
        <h2>Ad copy that actually converts — written in seconds.</h2>
        <p>Stop staring at a blank ad form. Enter your trade and city. Grittie writes Google-compliant headlines and descriptions built around what homeowners actually search.</p>
        <ul class="f-row__bullets f-row__bullets--light">
          <li>Trade-specific language homeowners respond to</li>
          <li>Enforces 30-char headline and 90-char description limits</li>
          <li>Live quality scoring — improve before you export</li>
          <li>One-click import directly into Google Ads</li>
        </ul>
      </div>

      <div class="f-row__visual">
        <div class="f-mock f-mock--rsa f-mock--concrete">
          <div class="f-mock__chrome f-mock__chrome--light">
            <div class="f-mock__dots-wrap">
              <span class="f-mock__dot f-mock__dot--r"></span>
              <span class="f-mock__dot f-mock__dot--y"></span>
              <span class="f-mock__dot f-mock__dot--g"></span>
            </div>
            <span class="f-mock__chrome-label f-mock__chrome-label--dark">RSA Generator &middot; HVAC &middot; Phoenix AZ</span>
          </div>
          <div class="f-mock__body">
            <div class="f-rsa-label">Headlines <span class="f-rsa-count">4 / 15</span></div>
            <div class="f-rsa-row f-rsa-row--ok">
              <div class="f-rsa-row__text">Phoenix HVAC Experts</div>
              <div class="f-rsa-row__bar"><div class="f-rsa-bar" style="width:63%"></div></div>
              <div class="f-rsa-row__chars f-rsa-row__chars--ok">19/30</div>
            </div>
            <div class="f-rsa-row f-rsa-row--ok">
              <div class="f-rsa-row__text">Same-Day AC Repair</div>
              <div class="f-rsa-row__bar"><div class="f-rsa-bar" style="width:60%"></div></div>
              <div class="f-rsa-row__chars f-rsa-row__chars--ok">18/30</div>
            </div>
            <div class="f-rsa-row f-rsa-row--ok">
              <div class="f-rsa-row__text">Licensed &amp; Insured HVAC</div>
              <div class="f-rsa-row__bar"><div class="f-rsa-bar" style="width:73%"></div></div>
              <div class="f-rsa-row__chars f-rsa-row__chars--ok">22/30</div>
            </div>
            <div class="f-rsa-row f-rsa-row--warn">
              <div class="f-rsa-row__text">Free Diagnostic + Same Day Service</div>
              <div class="f-rsa-row__bar"><div class="f-rsa-bar f-rsa-bar--warn" style="width:100%"></div></div>
              <div class="f-rsa-row__chars f-rsa-row__chars--warn">34/30 ⚠</div>
            </div>
            <div class="f-rsa-score">
              <div class="f-rsa-score__label">Quality Score</div>
              <div class="f-rsa-score__bar"><div class="f-rsa-score__fill" style="width:72%"></div></div>
              <div class="f-rsa-score__val">Good (7.2 / 10)</div>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</section>

<!-- ░░░░░░░░░░░░░  F3 — NEGATIVE KEYWORDS  ░░░░░░░░░░░░░ -->
<section class="f-row">
  <div class="container">
    <div class="f-row__inner">

      <div class="f-row__copy">
        <div class="f-row__step">03</div>
        <div class="f-row__kicker">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
          Negative Keyword Engine
        </div>
        <h2>Stop paying $80 for someone searching "HVAC school."</h2>
        <p>Irrelevant clicks are the hidden budget killer. Grittie mines your search term reports daily and adds negatives before they drain your budget.</p>
        <ul class="f-row__bullets">
          <li>Trade-specific negative libraries for 12 contractor types</li>
          <li>Auto-detects DIY queries, job seekers, geographic mismatches</li>
          <li>Monthly audit reports show dollars saved per keyword</li>
          <li>Competitor exclusion protection built in</li>
        </ul>
      </div>

      <div class="f-row__visual">
        <div class="f-mock f-mock--kw">
          <div class="f-mock__chrome">
            <div class="f-mock__dots-wrap">
              <span class="f-mock__dot f-mock__dot--r"></span>
              <span class="f-mock__dot f-mock__dot--y"></span>
              <span class="f-mock__dot f-mock__dot--g"></span>
            </div>
            <span class="f-mock__chrome-label">Negative Keywords &mdash; HVAC &middot; 143 active</span>
          </div>
          <div class="f-mock__body">
            <div class="f-kw-filters">
              <span class="f-kw-filter f-kw-filter--on">All <em>143</em></span>
              <span class="f-kw-filter">DIY <em>54</em></span>
              <span class="f-kw-filter">Jobs <em>38</em></span>
              <span class="f-kw-filter">Parts <em>29</em></span>
            </div>
            <div class="f-kw-cloud">
              <span class="f-kw-pill f-kw-pill--diy">how to fix ac yourself</span>
              <span class="f-kw-pill f-kw-pill--job">hvac technician jobs</span>
              <span class="f-kw-pill f-kw-pill--diy">diy furnace repair</span>
              <span class="f-kw-pill f-kw-pill--part">carrier hvac parts</span>
              <span class="f-kw-pill f-kw-pill--job">free hvac certification</span>
              <span class="f-kw-pill f-kw-pill--diy">ac recharge kit</span>
              <span class="f-kw-pill f-kw-pill--job">hvac school near me</span>
              <span class="f-kw-pill f-kw-pill--part">furnace filter</span>
              <span class="f-kw-pill f-kw-pill--diy">fix heat pump myself</span>
            </div>
            <div class="f-kw-savings">Estimated monthly savings: <strong>$520</strong></div>
          </div>
        </div>
      </div>

    </div>
  </div>
</section>

<!-- ░░░░░░░░░░░░░  F4 — BUDGET  ░░░░░░░░░░░░░ -->
<section class="f-row f-row--flip f-row--charcoal">
  <div class="container">
    <div class="f-row__inner">

      <div class="f-row__copy f-row__copy--light">
        <div class="f-row__step f-row__step--light">04</div>
        <div class="f-row__kicker f-row__kicker--light">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/></svg>
          Budget Optimizer
        </div>
        <h2>Spend where it works. Pull back where it doesn't.</h2>
        <p>Grittie analyzes every campaign daily and surfaces budget shifts from underperformers to your best converters — calibrated to your trade's seasonal demand.</p>
        <ul class="f-row__bullets f-row__bullets--light">
          <li>Seasonal recommendations by trade type</li>
          <li>Campaign ROI scoring — see every dollar's impact</li>
          <li>One-click reallocation with approval gate</li>
          <li>Pacing alerts before you overspend mid-month</li>
        </ul>
      </div>

      <div class="f-row__visual">
        <div class="f-mock f-mock--budget f-mock--concrete">
          <div class="f-mock__chrome f-mock__chrome--light">
            <div class="f-mock__dots-wrap">
              <span class="f-mock__dot f-mock__dot--r"></span>
              <span class="f-mock__dot f-mock__dot--y"></span>
              <span class="f-mock__dot f-mock__dot--g"></span>
            </div>
            <span class="f-mock__chrome-label f-mock__chrome-label--dark">Budget Performance &middot; Nov 2024</span>
          </div>
          <div class="f-mock__body">
            <div class="f-budget-row">
              <div class="f-budget-label">AC Repair</div>
              <div class="f-budget-track"><div class="f-budget-fill f-budget-fill--hi" style="width:88%"></div></div>
              <div class="f-budget-roi f-budget-roi--hi">4.2×</div>
            </div>
            <div class="f-budget-row">
              <div class="f-budget-label">Furnace Install</div>
              <div class="f-budget-track"><div class="f-budget-fill f-budget-fill--hi" style="width:76%"></div></div>
              <div class="f-budget-roi f-budget-roi--hi">3.8×</div>
            </div>
            <div class="f-budget-row">
              <div class="f-budget-label">Emergency Heat</div>
              <div class="f-budget-track"><div class="f-budget-fill f-budget-fill--med" style="width:52%"></div></div>
              <div class="f-budget-roi f-budget-roi--med">2.1×</div>
            </div>
            <div class="f-budget-row">
              <div class="f-budget-label">AC Tune-Up</div>
              <div class="f-budget-track"><div class="f-budget-fill f-budget-fill--lo" style="width:28%"></div></div>
              <div class="f-budget-roi f-budget-roi--lo">0.8× ↓</div>
            </div>
            <div class="f-budget-tip">
              💡 Move <strong>$220/mo</strong> from AC Tune-Up → AC Repair for <strong>+$460</strong> projected ROI
              <span class="f-budget-tip__approve">Approve →</span>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</section>

<!-- ░░░░░░░░░░░░░  F5 — LEAD TRACKING  ░░░░░░░░░░░░░ -->
<section class="f-row">
  <div class="container">
    <div class="f-row__inner">

      <div class="f-row__copy">
        <div class="f-row__step">05</div>
        <div class="f-row__kicker">
          <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81a19.79 19.79 0 01-3.07-8.67A2 2 0 012 .84h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.09 8.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 15.92v1z"/></svg>
          Lead Tracking
        </div>
        <h2>Know which keywords book jobs — not just which get clicks.</h2>
        <p>Close the loop between ad spend and booked revenue. See exactly which keyword triggered each call and form submission — updated daily.</p>
        <ul class="f-row__bullets">
          <li>Call tracking links each inbound call to the ad that drove it</li>
          <li>Form attribution connects conversions to exact keywords</li>
          <li>Cost-per-lead by campaign, ad group, and keyword</li>
          <li>Month-over-month trend comparisons</li>
        </ul>
      </div>

      <div class="f-row__visual">
        <div class="f-mock f-mock--leads">
          <div class="f-mock__chrome">
            <div class="f-mock__dots-wrap">
              <span class="f-mock__dot f-mock__dot--r"></span>
              <span class="f-mock__dot f-mock__dot--y"></span>
              <span class="f-mock__dot f-mock__dot--g"></span>
            </div>
            <span class="f-mock__chrome-label">Lead Dashboard &middot; November 2024</span>
          </div>
          <div class="f-mock__body">
            <div class="f-leads-kpis">
              <div class="f-leads-kpi">
                <div class="f-leads-kpi__val">84</div>
                <div class="f-leads-kpi__label">Total Leads</div>
                <div class="f-leads-kpi__delta f-leads-kpi__delta--up">↑ 12%</div>
              </div>
              <div class="f-leads-kpi">
                <div class="f-leads-kpi__val">$31</div>
                <div class="f-leads-kpi__label">Cost / Lead</div>
                <div class="f-leads-kpi__delta f-leads-kpi__delta--up">↓ $4</div>
              </div>
              <div class="f-leads-kpi">
                <div class="f-leads-kpi__val">18%</div>
                <div class="f-leads-kpi__label">Call Conv.</div>
                <div class="f-leads-kpi__delta">→ flat</div>
              </div>
            </div>
            <div class="f-leads-tbl">
              <div class="f-leads-tbl-hd">
                <span>Keyword</span><span>Leads</span><span>CPL</span>
              </div>
              <div class="f-leads-tbl-row">
                <span>ac repair phoenix</span><span>24</span><span class="f-cpl f-cpl--good">$22</span>
              </div>
              <div class="f-leads-tbl-row">
                <span>hvac company near me</span><span>18</span><span class="f-cpl f-cpl--good">$28</span>
              </div>
              <div class="f-leads-tbl-row">
                <span>furnace replacement cost</span><span>11</span><span class="f-cpl f-cpl--mid">$44</span>
              </div>
              <div class="f-leads-tbl-row">
                <span>emergency ac repair</span><span>9</span><span class="f-cpl f-cpl--mid">$51</span>
              </div>
            </div>
          </div>
        </div>
      </div>

    </div>
  </div>
</section>

<?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();

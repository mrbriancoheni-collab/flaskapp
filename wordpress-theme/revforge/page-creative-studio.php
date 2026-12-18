<?php
/**
 * Template Name: AI Creative Studio
 */
get_header();
?>

<main id="main">

    <!-- Hero -->
    <section style="background:var(--charcoal);padding:100px 0 80px;">
        <div class="container">
            <div style="max-width:720px">
                <span class="section-eyebrow" style="color:var(--lime)">AI Creative Studio</span>
                <h1 style="color:var(--white);font-size:clamp(2rem,4vw,3rem);line-height:1.1;margin:16px 0 24px;">Ad creative built for trade contractors. Headlines that stop the scroll, copy that closes the&nbsp;job.</h1>
                <p style="color:#ccc;font-size:1.125rem;line-height:1.65;max-width:600px;margin-bottom:36px;">Generic ad copy doesn't win HVAC, plumbing, or roofing jobs. Grittie's AI Creative Studio generates headlines, descriptions, and imagery tailored to your specific trade, service area, and season — creative that speaks directly to a homeowner who needs help now.</p>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-lg">Start for Free</a>
                    <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg" style="border-color:#fff;color:#fff;">View Pricing</a>
                </div>
            </div>
        </div>
    </section>

    <!-- Stats -->
    <section style="background:var(--orange);padding:40px 0;">
        <div class="container">
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px;text-align:center;">
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">+34%</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">higher CTR with trade-specific ad copy</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">60s</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">to generate a full ad creative set</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">∞</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">variations — test as many as you want</div>
                </div>
            </div>
        </div>
    </section>

    <!-- How it works -->
    <section style="padding:80px 0;background:var(--white);">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">How it works</span>
                <h2>Describe your service. AI builds the&nbsp;creative.</h2>
                <p>The Creative Studio knows your trade, your market, and what makes homeowners click. Tell it what you're promoting and it handles the rest.</p>
            </div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:32px;margin-top:48px;">
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--charcoal);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--lime)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Headlines &amp; descriptions</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">Generate Google Responsive Search Ad headlines and descriptions optimized for your trade and service, with strong CTAs and urgency triggers.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--violet);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--orange)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Ad images &amp; graphics</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">AI generates visual ad creative for Facebook and Instagram — sized and optimized for each placement and audience.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--orange);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--charcoal)" stroke-width="2.5"><path d="M3 3h18v4H3zM3 10h18v4H3zM3 17h18v4H3z"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Industry presets</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">Pre-loaded with proven frameworks for HVAC, plumbing, electrical, roofing, pest control, landscaping, and more.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- Features list -->
    <section style="padding:80px 0;background:var(--concrete);">
        <div class="container">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center;">
                <div>
                    <span class="section-eyebrow">What's included</span>
                    <h2 style="margin:12px 0 32px;">Ad creative across every format and&nbsp;channel</h2>
                    <div style="display:flex;flex-direction:column;gap:20px;">
                        <?php
                        $features = [
                            ['Google RSA headline & description generator', 'Up to 15 headlines and 4 descriptions per ad group, written to maximize Ad Strength scores.'],
                            ['Facebook & Instagram ad copy', 'Primary text, headlines, and CTAs written for cold audiences, warm retargeting, and existing customers.'],
                            ['Seasonal campaign generator', 'One-click campaign creative for seasonal pushes: "AC tune-up season", "winter heating", "spring landscaping".'],
                            ['AI image generation', 'Generates on-brand ad images using your business name, colors, and service to create scroll-stopping visuals.'],
                            ['A/B variation builder', 'Spin up multiple creative variants so you can test which angles drive the best results.'],
                            ['Industry-specific tone', 'Understands the difference between HVAC urgency copy and landscaping transformation copy — trained on what converts.'],
                        ];
                        foreach ( $features as $f ) : ?>
                        <div style="display:flex;gap:16px;align-items:flex-start;">
                            <div style="width:24px;height:24px;background:var(--charcoal);border-radius:50%;border:2px solid var(--charcoal);flex-shrink:0;display:flex;align-items:center;justify-content:center;margin-top:2px;">
                                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="3.5"><polyline points="20 6 9 17 4 12"/></svg>
                            </div>
                            <div>
                                <strong><?php echo esc_html( $f[0] ); ?></strong>
                                <p style="color:var(--gravel);font-size:.875rem;margin-top:4px;line-height:1.5;"><?php echo esc_html( $f[1] ); ?></p>
                            </div>
                        </div>
                        <?php endforeach; ?>
                    </div>
                </div>
                <div style="background:var(--charcoal);border:2px solid var(--charcoal);border-radius:16px;padding:40px;box-shadow:8px 8px 0 var(--lime)">
                    <div style="color:var(--lime);font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:20px;">Creative Studio Output</div>
                    <div style="margin-bottom:20px;">
                        <div style="color:#aaa;font-size:.75rem;margin-bottom:8px;text-transform:uppercase;letter-spacing:.08em;">Headlines generated for: HVAC Repair — Phoenix AZ</div>
                        <?php
                        $headlines = [
                            'Same-Day AC Repair in Phoenix',
                            '$49 Diagnostic — Book Online Today',
                            'Licensed &amp; Insured Since 2008',
                            'Beat the Heat — We\'re Available Now',
                            'No Surprise Fees. 5-Star Service.',
                        ];
                        foreach ( $headlines as $h ) : ?>
                        <div style="color:#fff;font-size:.8125rem;padding:6px 10px;background:rgba(255,255,255,.08);border-radius:6px;margin-bottom:6px;"><?php echo esc_html( $h ); ?></div>
                        <?php endforeach; ?>
                    </div>
                    <div style="color:var(--lime);font-size:.75rem;font-weight:600;">5 headlines generated in 3.2 seconds</div>
                </div>
            </div>
        </div>
    </section>

    <!-- CTA -->
    <section class="cta-band">
        <div class="container">
            <div class="cta-band__inner">
                <h2>Stop using generic ad copy. Create creative that speaks to your&nbsp;customers.</h2>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-lg">Get Started Free</a>
                    <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg">View Pricing</a>
                </div>
            </div>
        </div>
    </section>

</main>

<?php get_footer(); ?>

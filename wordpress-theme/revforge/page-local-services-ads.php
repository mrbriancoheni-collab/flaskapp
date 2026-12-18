<?php
/**
 * Template Name: Local Services Ads Agent
 */
get_header();
?>

<main id="main">

    <!-- Hero -->
    <section style="background:var(--charcoal);padding:100px 0 80px;">
        <div class="container">
            <div style="max-width:720px">
                <span class="section-eyebrow" style="color:var(--lime)">Local Services Ads Agent</span>
                <h1 style="color:var(--white);font-size:clamp(2rem,4vw,3rem);line-height:1.1;margin:16px 0 24px;">The green checkmark listings above everything else in local&nbsp;search.</h1>
                <p style="color:#ccc;font-size:1.125rem;line-height:1.65;max-width:600px;margin-bottom:36px;">Google Local Services Ads put your business at the very top — above regular Google Ads and organic results. Grittie's AI manages your LSA profile, optimizes your bid per lead, and handles disputes so you only pay for real customers.</p>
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
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">3×</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">higher visibility than Google Ads</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">$0</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">upfront ad spend — pay per lead</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">+74%</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">more trust with the Google Guarantee badge</div>
                </div>
            </div>
        </div>
    </section>

    <!-- How it works -->
    <section style="padding:80px 0;background:var(--white);">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">How it works</span>
                <h2>Your LSA profile, managed by&nbsp;AI</h2>
                <p>Local Services Ads are powerful but time-consuming to manage. Grittie automates every piece.</p>
            </div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:32px;margin-top:48px;">
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--orange);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" style="color:var(--charcoal)"><path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Profile optimization</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">AI fills every field, selects the right service categories, and keeps your profile complete — the factors that drive LSA rankings.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--violet);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--orange)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><path d="M12 20h9M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Bid management</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">Automatically adjusts your per-lead bid based on job type, seasonality, and competition — maximizing leads within your monthly budget.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--charcoal);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9M13.73 21a2 2 0 01-3.46 0"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Lead dispute filing</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">AI reviews every lead and automatically disputes bad ones — wrong service area, spam calls, duplicate charges — so you never pay for a dud.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- Features -->
    <section style="padding:80px 0;background:var(--concrete);">
        <div class="container">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center;">
                <div>
                    <span class="section-eyebrow">What's included</span>
                    <h2 style="margin:12px 0 32px;">Everything your LSA needs to rank and&nbsp;win</h2>
                    <div style="display:flex;flex-direction:column;gap:20px;">
                        <?php
                        $features = [
                            ['Google Guarantee badge management', 'Stay verified and display the Google Guarantee that makes customers choose you over competitors.'],
                            ['Review request automation', 'Automatically send review requests to LSA customers, feeding the review count that boosts your rank.'],
                            ['Service area management', 'AI monitors your coverage radius and suggests expansions or adjustments based on lead quality.'],
                            ['Weekly performance reports', 'Plain-English summaries of leads received, cost per lead, and dispute outcomes.'],
                            ['Budget pacing controls', 'Set a monthly lead budget and the AI manages daily spend to never go over.'],
                        ];
                        foreach ( $features as $f ) : ?>
                        <div style="display:flex;gap:16px;align-items:flex-start;">
                            <div style="width:24px;height:24px;background:var(--orange);border-radius:50%;border:2px solid var(--charcoal);flex-shrink:0;display:flex;align-items:center;justify-content:center;margin-top:2px;">
                                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="var(--charcoal)" stroke-width="3.5"><polyline points="20 6 9 17 4 12"/></svg>
                            </div>
                            <div>
                                <strong><?php echo esc_html( $f[0] ); ?></strong>
                                <p style="color:var(--gravel);font-size:.875rem;margin-top:4px;line-height:1.5;"><?php echo esc_html( $f[1] ); ?></p>
                            </div>
                        </div>
                        <?php endforeach; ?>
                    </div>
                </div>
                <div style="background:var(--charcoal);border:2px solid var(--charcoal);border-radius:16px;padding:40px;box-shadow:8px 8px 0 var(--orange)">
                    <div style="color:var(--lime);font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:20px;">LSA Agent Activity</div>
                    <div style="display:flex;flex-direction:column;gap:14px;">
                        <?php
                        $activity = [
                            ['Lead dispute filed', '12-year-old called asking for homework help', '#FF5A1F'],
                            ['Bid adjusted', 'HVAC repair +$4/lead — competition spiked', 'var(--lime)'],
                            ['Review request sent', '(602) 555-0147 — job completed today', 'var(--lime)'],
                            ['Profile updated', 'Added emergency service hours', 'var(--lime)'],
                        ];
                        foreach ( $activity as $item ) : ?>
                        <div style="display:flex;gap:12px;align-items:flex-start;">
                            <span style="width:8px;height:8px;border-radius:50%;background:<?php echo $item[2]; ?>;flex-shrink:0;margin-top:6px;"></span>
                            <div>
                                <div style="color:#fff;font-size:.8125rem;font-weight:600;"><?php echo esc_html( $item[0] ); ?></div>
                                <div style="color:#aaa;font-size:.75rem;margin-top:2px;"><?php echo esc_html( $item[1] ); ?></div>
                            </div>
                        </div>
                        <?php endforeach; ?>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- CTA -->
    <section class="cta-band">
        <div class="container">
            <div class="cta-band__inner">
                <h2>Start capturing leads that show up at the top of local&nbsp;search.</h2>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-lg">Get Started Free</a>
                    <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg">View Pricing</a>
                </div>
            </div>
        </div>
    </section>

</main>

<?php get_footer(); ?>

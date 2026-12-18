<?php
/**
 * Template Name: Google Business Profile Agent
 */
get_header();
?>

<main id="main">

    <!-- Hero -->
    <section style="background:var(--charcoal);padding:100px 0 80px;">
        <div class="container">
            <div style="max-width:720px">
                <span class="section-eyebrow" style="color:var(--lime)">Google Business Profile Agent</span>
                <h1 style="color:var(--white);font-size:clamp(2rem,4vw,3rem);line-height:1.1;margin:16px 0 24px;">The map pack is where local jobs are won. AI keeps you at the&nbsp;top.</h1>
                <p style="color:#ccc;font-size:1.125rem;line-height:1.65;max-width:600px;margin-bottom:36px;">Your Google Business Profile is the most important free asset a trade contractor has. Grittie's AI publishes posts, responds to questions, adds photos, and keeps every field optimized — sending Google the freshness signals that push your pin to the top of the map pack.</p>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-lg">Start for Free</a>
                    <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg" style="border-color:#fff;color:#fff;">View Pricing</a>
                </div>
            </div>
        </div>
    </section>

    <!-- Stats -->
    <section style="background:var(--violet);padding:40px 0;">
        <div class="container">
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:24px;text-align:center;">
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--lime)">76%</div>
                    <div style="font-size:.875rem;font-weight:600;color:#fff;margin-top:4px">of "near me" searches end in a store visit or call</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--lime)">4.5×</div>
                    <div style="font-size:.875rem;font-weight:600;color:#fff;margin-top:4px">more views for profiles that post weekly</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--lime)">Top 3</div>
                    <div style="font-size:.875rem;font-weight:600;color:#fff;margin-top:4px">the only positions that drive real call volume</div>
                </div>
            </div>
        </div>
    </section>

    <!-- How it works -->
    <section style="padding:80px 0;background:var(--white);">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">How it works</span>
                <h2>Always-on GBP management, zero manual&nbsp;work</h2>
                <p>Most contractors set their GBP once and forget it. Grittie's AI treats it like the highest-ROI marketing channel it is.</p>
            </div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:32px;margin-top:48px;">
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--violet);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--orange)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><path d="M12 20h9M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Weekly GBP posts</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">AI writes and publishes relevant, keyword-rich posts about your services, seasonal offers, and completed jobs — the freshness signal Google rewards.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--orange);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--charcoal)" stroke-width="2.5"><path d="M21 15a2 2 0 01-2 2H7l-4 4V5a2 2 0 012-2h14a2 2 0 012 2z"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Q&amp;A management</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">Monitors and answers questions from potential customers on your GBP — including pre-loading strategic Q&amp;As that surface your best keywords.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--charcoal);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="8.5" cy="8.5" r="1.5"/><polyline points="21 15 16 10 5 21"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Profile completeness</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">Ensures hours, services, attributes, and categories are complete and accurate — the foundation every ranking factor builds on.</p>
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
                    <h2 style="margin:12px 0 32px;">Complete map pack optimization in one&nbsp;agent</h2>
                    <div style="display:flex;flex-direction:column;gap:20px;">
                        <?php
                        $features = [
                            ['Automated GBP posting', 'AI publishes 2–4 posts per week to keep your profile active and visible in local search.'],
                            ['Service area optimization', 'Ensures your service area is set correctly to capture nearby searches without over-reaching.'],
                            ['Photo publishing', 'Schedules and publishes job photos to your GBP, one of the strongest ranking factors for the map pack.'],
                            ['Review monitoring', 'Flags every new review for your attention and drafts responses the moment they appear.'],
                            ['Category & attribute audit', 'AI scans competitors to ensure your primary and secondary categories give you the strongest local ranking.'],
                            ['Insight reports', 'Weekly summary of profile views, search queries used to find you, and calls driven by your GBP.'],
                        ];
                        foreach ( $features as $f ) : ?>
                        <div style="display:flex;gap:16px;align-items:flex-start;">
                            <div style="width:24px;height:24px;background:var(--violet);border-radius:50%;border:2px solid var(--charcoal);flex-shrink:0;display:flex;align-items:center;justify-content:center;margin-top:2px;">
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
                <div style="background:var(--charcoal);border:2px solid var(--charcoal);border-radius:16px;padding:40px;box-shadow:8px 8px 0 var(--violet)">
                    <div style="color:var(--lime);font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:20px;">GBP Agent Activity</div>
                    <div style="display:flex;flex-direction:column;gap:14px;">
                        <?php
                        $activity = [
                            ['Post published', '"Summer AC tune-up — book before June fills up"', 'var(--lime)'],
                            ['Q&A answered', '"Do you service Scottsdale?" → Yes, confirmed', 'var(--lime)'],
                            ['Photo added', '5 job photos from this week uploaded', 'var(--lime)'],
                            ['Category update', 'Added "HVAC contractor" as secondary category', '#FF5A1F'],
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
                <h2>Rank higher in the map pack. Get more calls from customers who are ready to&nbsp;book.</h2>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-lg">Get Started Free</a>
                    <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg">View Pricing</a>
                </div>
            </div>
        </div>
    </section>

</main>

<?php get_footer(); ?>

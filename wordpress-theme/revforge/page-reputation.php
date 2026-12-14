<?php
/**
 * Template Name: Reputation Agent
 */
get_header();
?>

<main id="main">

    <!-- Hero -->
    <section style="background:var(--charcoal);padding:100px 0 80px;">
        <div class="container">
            <div style="max-width:720px">
                <span class="section-eyebrow" style="color:var(--lime)">Reputation Agent</span>
                <h1 style="color:var(--white);font-size:clamp(2rem,4vw,3rem);line-height:1.1;margin:16px 0 24px;">Your reviews are your most powerful sales tool. AI makes sure they work for&nbsp;you.</h1>
                <p style="color:#ccc;font-size:1.125rem;line-height:1.65;max-width:600px;margin-bottom:36px;">93% of customers read reviews before choosing a contractor. Grittie's Reputation Agent monitors Google and Yelp in real time, drafts professional responses to every review, and flags issues before they hurt your business — all without you lifting a finger.</p>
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
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">93%</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">of customers read reviews before hiring</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">+18%</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">conversion rate when you respond to reviews</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--charcoal)">&lt;24h</div>
                    <div style="font-size:.875rem;font-weight:600;color:var(--charcoal);margin-top:4px">response time the AI maintains automatically</div>
                </div>
            </div>
        </div>
    </section>

    <!-- How it works -->
    <section style="padding:80px 0;background:var(--white);">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">How it works</span>
                <h2>Real-time review management, powered by&nbsp;AI</h2>
                <p>The Reputation Agent watches both your Google Business Profile and Yelp listing around the clock.</p>
            </div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:32px;margin-top:48px;">
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--orange);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--charcoal)" stroke-width="2.5"><path d="M18 8A6 6 0 006 8c0 7-3 9-3 9h18s-3-2-3-9M13.73 21a2 2 0 01-3.46 0"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Instant alert</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">New review lands on Google or Yelp — you're notified within minutes, with a summary and sentiment analysis.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--violet);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--orange)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><path d="M12 20h9M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">AI response draft</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">AI crafts a professional, personalized response in your brand voice — ready to publish with one click or auto-published on your approval.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--charcoal);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Reputation dashboard</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">Unified view of all reviews across platforms, your average rating trend, response rate, and sentiment breakdown over time.</p>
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
                    <h2 style="margin:12px 0 32px;">Every review platform. One&nbsp;dashboard.</h2>
                    <div style="display:flex;flex-direction:column;gap:20px;">
                        <?php
                        $features = [
                            ['Google & Yelp monitoring', 'Single dashboard for all reviews across both platforms — no switching tabs, no missed reviews.'],
                            ['AI response drafting', 'Tailored responses that acknowledge the specific job, reflect your tone, and always thank the customer.'],
                            ['Negative review alerts', 'Immediate notification on 1–2 star reviews so you can respond quickly before they affect your ranking.'],
                            ['Review request automation', 'AI sends post-job review requests at the right time to maximize positive reviews without being pushy.'],
                            ['Sentiment trend tracking', 'Weekly charts showing your rating trajectory, top complaint themes, and what customers love most.'],
                            ['Competitor benchmarking', 'See how your review count and average rating stack up against your top local competitors.'],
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
                    <div style="color:var(--lime);font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:20px;">Reputation Agent Activity</div>
                    <div style="display:flex;flex-direction:column;gap:14px;">
                        <?php
                        $activity = [
                            ['5-star review — Google', '"Best HVAC company I\'ve ever used." — Jennifer K.', 'var(--lime)'],
                            ['Response drafted', 'Thank you Jennifer! It was a pleasure... [1-click publish]', 'var(--lime)'],
                            ['2-star alert', '"They were 45 min late." — Flagged for your attention', '#FF5A1F'],
                            ['Review request sent', 'Post-job SMS sent to 3 customers from yesterday', 'var(--lime)'],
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
                <h2>Turn every job into a 5-star review that wins the next&nbsp;one.</h2>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-lg">Get Started Free</a>
                    <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg">View Pricing</a>
                </div>
            </div>
        </div>
    </section>

</main>

<?php get_footer(); ?>

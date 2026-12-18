<?php
/**
 * Template Name: Facebook Ads Grader
 */
get_header();
?>

<main id="main">

    <!-- Hero -->
    <section style="background:var(--charcoal);padding:100px 0 80px;">
        <div class="container">
            <div style="max-width:720px">
                <span class="section-eyebrow" style="color:var(--lime)">Free Tool</span>
                <h1 style="color:var(--white);font-size:clamp(2rem,4vw,3rem);line-height:1.1;margin:16px 0 24px;">See exactly why your Facebook and Instagram ads aren't generating enough&nbsp;leads.</h1>
                <p style="color:#ccc;font-size:1.125rem;line-height:1.65;max-width:600px;margin-bottom:36px;">The Grittie Facebook Ads Grader connects to your Meta ad account and delivers a free PDF report identifying targeting gaps, creative fatigue, audience overlap, and the specific fixes that would lower your cost per lead immediately.</p>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>fb-ads-grader" class="btn btn-primary btn-lg">Grade My Facebook Ads Free</a>
                    <span style="color:#aaa;font-size:.875rem;align-self:center;">No credit card required</span>
                </div>
            </div>
        </div>
    </section>

    <!-- What you get -->
    <section style="padding:80px 0;background:var(--white);">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">What you get</span>
                <h2>A full Meta ads audit — in 5&nbsp;minutes</h2>
                <p>Connect your Facebook Business account, run the analysis, and receive your personalized grader report for free.</p>
            </div>

            <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:32px;margin-top:48px;">
                <?php
                $checks = [
                    ['Audience Targeting Analysis', 'Is your audience too broad, too narrow, or overlapping between ad sets? The grader identifies targeting inefficiencies eating your budget.'],
                    ['Creative Performance Scoring', 'Which of your images and videos are fatigued? The grader flags creative that's been seen too many times and is hurting your frequency metrics.'],
                    ['Cost Per Lead Benchmarking', 'See how your CPL compares to industry benchmarks for trade contractors in your area — and what\'s pulling it up.'],
                    ['Ad Set Overlap Report', 'Facebook won\'t tell you when your own ad sets are competing against each other. The grader finds every overlap.'],
                    ['Conversion Tracking Audit', 'Is your Pixel firing correctly? Missing conversion events cost you the data Meta needs to optimize delivery.'],
                    ['Campaign Structure Review', 'Are you running too many campaigns with too little budget? Structural fragmentation kills performance on Meta.'],
                ];
                foreach ( $checks as $i => $check ) : ?>
                <div style="display:flex;gap:20px;padding:28px;background:var(--concrete);border:2px solid var(--charcoal);border-radius:12px;box-shadow:4px 4px 0 <?php echo $i % 2 === 0 ? 'var(--orange)' : 'var(--violet)'; ?>">
                    <div style="width:44px;height:44px;background:<?php echo $i % 2 === 0 ? 'var(--violet)' : 'var(--orange)'; ?>;border:2px solid var(--charcoal);border-radius:10px;display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="<?php echo $i % 2 === 0 ? 'var(--lime)' : 'var(--charcoal)'; ?>" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
                    </div>
                    <div>
                        <strong style="font-size:1rem;display:block;margin-bottom:6px;"><?php echo esc_html( $check[0] ); ?></strong>
                        <p style="color:var(--gravel);font-size:.875rem;line-height:1.6;margin:0;"><?php echo esc_html( $check[1] ); ?></p>
                    </div>
                </div>
                <?php endforeach; ?>
            </div>
        </div>
    </section>

    <!-- Sample report -->
    <section style="padding:80px 0;background:var(--concrete);">
        <div class="container">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center;">
                <div>
                    <span class="section-eyebrow">Your report</span>
                    <h2 style="margin:12px 0 20px;">Real data from your account, not generic&nbsp;advice</h2>
                    <p style="color:var(--gravel);line-height:1.65;margin-bottom:24px;">The Facebook Ads Grader pulls your actual campaign, ad set, and ad-level data from Meta and builds a report with specific findings and an actionable fix list.</p>
                    <ul style="list-style:none;display:flex;flex-direction:column;gap:12px;">
                        <?php
                        $items = ['Account-level performance grade (A–F)', 'Campaign and ad set breakdown', 'Creative fatigue alerts', 'Prioritized fix list with estimated CPL impact', 'Shareable PDF download'];
                        foreach ( $items as $item ) : ?>
                        <li style="display:flex;gap:12px;align-items:center;">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--violet)" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
                            <span style="font-size:.9375rem;"><?php echo esc_html( $item ); ?></span>
                        </li>
                        <?php endforeach; ?>
                    </ul>
                    <div style="margin-top:36px;">
                        <a href="<?php echo revforge_app_url(); ?>fb-ads-grader" class="btn btn-primary btn-lg">Grade My Facebook Ads Free</a>
                    </div>
                </div>
                <div style="background:var(--charcoal);border:2px solid var(--charcoal);border-radius:16px;padding:40px;box-shadow:8px 8px 0 var(--violet)">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
                        <div style="color:var(--lime);font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;">Grittie FB Ads Grade Report</div>
                        <div style="font-family:var(--font-display);font-size:2rem;color:var(--orange)">B-</div>
                    </div>
                    <div style="display:flex;flex-direction:column;gap:14px;">
                        <?php
                        $scores = [
                            ['Cost Per Lead', '$38.40', 55, 'var(--orange)'],
                            ['Click-Through Rate', '1.4%', 40, '#FF5A1F'],
                            ['Frequency Score', '3.8 — fatigued', 25, '#FF5A1F'],
                            ['Conversion Rate', '8.2%', 70, 'var(--lime)'],
                        ];
                        foreach ( $scores as $s ) : ?>
                        <div>
                            <div style="display:flex;justify-content:space-between;margin-bottom:6px;">
                                <span style="color:#aaa;font-size:.8125rem;"><?php echo esc_html( $s[0] ); ?></span>
                                <span style="color:#fff;font-size:.8125rem;font-weight:600;"><?php echo esc_html( $s[1] ); ?></span>
                            </div>
                            <div style="background:rgba(255,255,255,.1);border-radius:4px;height:6px;">
                                <div style="width:<?php echo $s[2]; ?>%;background:<?php echo $s[3]; ?>;height:100%;border-radius:4px;"></div>
                            </div>
                        </div>
                        <?php endforeach; ?>
                    </div>
                    <div style="margin-top:24px;padding-top:20px;border-top:1px solid rgba(255,255,255,.1);">
                        <div style="color:var(--orange);font-size:.8125rem;font-weight:700;">Top priority: Creative fatigue — refresh ad images, frequency above 3.5</div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- CTA -->
    <section class="cta-band">
        <div class="container">
            <div class="cta-band__inner">
                <h2>Free. 5 minutes. Find out why your Facebook ads aren't converting.</h2>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>fb-ads-grader" class="btn btn-primary btn-lg">Grade My Facebook Ads</a>
                    <a href="<?php echo esc_url( home_url( '/ads-grader' ) ); ?>" class="btn btn-outline btn-lg">Also try: Google Ads Grader</a>
                </div>
            </div>
        </div>
    </section>

</main>

<?php get_footer(); ?>

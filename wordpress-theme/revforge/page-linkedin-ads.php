<?php
/**
 * Template Name: LinkedIn Agent
 */
get_header();
?>

<main id="main">

    <!-- Hero -->
    <section style="background:var(--charcoal);padding:100px 0 80px;">
        <div class="container">
            <div style="max-width:720px">
                <span class="section-eyebrow" style="color:var(--lime)">LinkedIn Agent</span>
                <h1 style="color:var(--white);font-size:clamp(2rem,4vw,3rem);line-height:1.1;margin:16px 0 24px;">Commercial jobs don't come from homeowners. Reach the decision-makers on&nbsp;LinkedIn.</h1>
                <p style="color:#ccc;font-size:1.125rem;line-height:1.65;max-width:600px;margin-bottom:36px;">Property managers, general contractors, facilities directors, and commercial real estate operators live on LinkedIn. Grittie's LinkedIn Agent publishes expert content that builds your authority and runs targeted campaigns that put your business in front of the people who write the big checks.</p>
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
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--lime)">4×</div>
                    <div style="font-size:.875rem;font-weight:600;color:#fff;margin-top:4px">higher average deal size from commercial vs residential</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--lime)">65M</div>
                    <div style="font-size:.875rem;font-weight:600;color:#fff;margin-top:4px">business decision-makers on LinkedIn</div>
                </div>
                <div>
                    <div style="font-family:var(--font-display);font-size:2.5rem;color:var(--lime)">2×</div>
                    <div style="font-size:.875rem;font-weight:600;color:#fff;margin-top:4px">higher lead conversion on LinkedIn vs other platforms for B2B</div>
                </div>
            </div>
        </div>
    </section>

    <!-- How it works -->
    <section style="padding:80px 0;background:var(--white);">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">How it works</span>
                <h2>Thought leadership plus targeted ads — without hiring a marketing&nbsp;team</h2>
                <p>The LinkedIn Agent runs two plays at once: organic content to build authority and paid campaigns to generate pipeline.</p>
            </div>
            <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:32px;margin-top:48px;">
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--violet);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--orange)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><path d="M12 20h9M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">AI content calendar</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">Publishes 3–4 posts per week — project spotlights, trade expertise, before/after results — positioning you as the authority in your market.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--orange);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--charcoal)" stroke-width="2.5"><path d="M17 21v-2a4 4 0 00-4-4H5a4 4 0 00-4 4v2M23 21v-2a4 4 0 00-3-3.87M16 3.13a4 4 0 010 7.75"/><circle cx="9" cy="7" r="4"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Precision targeting</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">LinkedIn campaigns that target by job title (Facilities Manager, Property Manager), industry, company size, and geography.</p>
                </div>
                <div style="text-align:center;padding:32px;">
                    <div style="width:52px;height:52px;background:var(--charcoal);border:2px solid var(--charcoal);border-radius:14px;display:flex;align-items:center;justify-content:center;margin:0 auto 20px;box-shadow:4px 4px 0 var(--violet)">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="var(--lime)" stroke-width="2.5"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                    </div>
                    <h3 style="font-size:1.1rem;margin-bottom:12px;">Campaign analytics</h3>
                    <p style="color:var(--gravel);font-size:.9375rem;line-height:1.6;">Track impressions, engagement, and leads generated by your LinkedIn campaigns in a weekly plain-English report.</p>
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
                    <h2 style="margin:12px 0 32px;">Everything you need to win commercial work on&nbsp;LinkedIn</h2>
                    <div style="display:flex;flex-direction:column;gap:20px;">
                        <?php
                        $features = [
                            ['Scheduled content posting', 'AI writes and publishes posts at optimal times — project showcases, expertise articles, local market insights.'],
                            ['Category-based content strategy', 'Content organized around your trade categories: service spotlights, educational posts, company culture, results.'],
                            ['LinkedIn ad campaign management', 'Sponsored content and lead gen forms targeted to commercial decision-makers in your service area.'],
                            ['Audience building', 'AI builds and refines custom and lookalike audiences based on your best commercial customers.'],
                            ['Lead form optimization', 'LinkedIn native lead forms configured to capture high-quality commercial inquiries directly in the platform.'],
                            ['Performance dashboard', 'Weekly reporting on reach, engagement, leads, and cost per commercial inquiry.'],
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
                    <div style="color:var(--lime);font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;margin-bottom:20px;">LinkedIn Agent Activity</div>
                    <div style="display:flex;flex-direction:column;gap:14px;">
                        <?php
                        $activity = [
                            ['Post published', '"3 things property managers always get wrong about HVAC contracts"', 'var(--lime)'],
                            ['Campaign update', 'Facilities Managers in Phoenix — 847 impressions this week', 'var(--lime)'],
                            ['Lead form submission', 'Commercial inquiry from Westbrook Properties', '#FF5A1F'],
                            ['Audience refined', 'Added "Real Estate" industry to targeting', 'var(--lime)'],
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
                <h2>Stop relying on referrals for commercial work. Build a pipeline on&nbsp;LinkedIn.</h2>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>register" class="btn btn-primary btn-lg">Get Started Free</a>
                    <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg">View Pricing</a>
                </div>
            </div>
        </div>
    </section>

</main>

<?php get_footer(); ?>

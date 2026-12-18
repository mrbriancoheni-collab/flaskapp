<?php
/**
 * Reusable SEO landing page template for trade × product combinations.
 * Accepts $args array with: trade, trade_pl, product, product_slug,
 * hero_h1, hero_sub, stat1_val, stat1_label, stat2_val, stat2_label,
 * stat3_val, stat3_label, faqs[], cta_h2
 */

$trade        = isset( $args['trade'] )       ? $args['trade']       : 'Trade';
$trade_pl     = isset( $args['trade_pl'] )    ? $args['trade_pl']    : 'trade contractors';
$product      = isset( $args['product'] )     ? $args['product']     : 'Advertising';
$product_slug = isset( $args['product_slug']) ? $args['product_slug']: '#';
$hero_h1      = isset( $args['hero_h1'] )     ? $args['hero_h1']     : "Grow Your $trade Business with Grittie";
$hero_sub     = isset( $args['hero_sub'] )    ? $args['hero_sub']    : "AI-powered $product campaigns built specifically for $trade_pl.";
$stat1_val    = isset( $args['stat1_val'] )   ? $args['stat1_val']   : '—';
$stat1_label  = isset( $args['stat1_label'] ) ? $args['stat1_label'] : '';
$stat2_val    = isset( $args['stat2_val'] )   ? $args['stat2_val']   : '—';
$stat2_label  = isset( $args['stat2_label'] ) ? $args['stat2_label'] : '';
$stat3_val    = isset( $args['stat3_val'] )   ? $args['stat3_val']   : '—';
$stat3_label  = isset( $args['stat3_label'] ) ? $args['stat3_label'] : '';
$faqs         = isset( $args['faqs'] )        ? $args['faqs']        : [];
$cta_h2       = isset( $args['cta_h2'] )      ? $args['cta_h2']      : "Start growing with Grittie";

/* Build the how-it-works steps per product */
if ( $product === 'Facebook Ads' ) {
    $steps = [
        [ 'num' => '01', 'title' => 'Connect your Meta Business account',    'desc' => 'Link your Facebook and Instagram pages. The agent audits your existing ads and builds a performance baseline.' ],
        [ 'num' => '02', 'title' => "Define your $trade service area",       'desc' => "Tell the agent your ZIP codes and the $trade jobs you want most. It builds the audience targeting from there." ],
        [ 'num' => '03', 'title' => 'AI creates ads, builds audiences, launches', 'desc' => 'The agent writes copy, generates creative, sets up retargeting, and continuously tests what drives the best leads.' ],
    ];
    $features = [
        'Lookalike audience building for local homeowners',
        'Lead form campaigns inside Facebook & Instagram',
        'Retargeting for website visitors who didn\'t book',
        "AI-generated ad copy for $trade services",
        'Automatic budget reallocation to best-performing ads',
        'Conversion tracking — calls and form fills by ad',
    ];
} elseif ( $product === 'Website' ) {
    $steps = [
        [ 'num' => '01', 'title' => "Answer 10 questions about your $trade business", 'desc' => "Your trade, service area, top services, and what makes you different. That's all the agent needs." ],
        [ 'num' => '02', 'title' => 'AI generates your full site with SEO copy', 'desc' => "Service pages, city landing pages, an About page, and contact form — all written to rank in $trade local searches." ],
        [ 'num' => '03', 'title' => 'Launch in 48 hours, then let the agent optimize', 'desc' => "The agent monitors rankings, refreshes seasonal content, and adds new local pages as your $trade business expands." ],
    ];
    $features = [
        'Full website live in 48 hours — no developer needed',
        "Local SEO pages for every city you serve $trade services",
        'Mobile-first design that loads in under 2 seconds',
        'Booking integrations and click-to-call buttons',
        'Review schema markup for Google star ratings',
        'Auto-updating seasonal and local content',
    ];
} else {
    /* Default: Google Ads */
    $steps = [
        [ 'num' => '01', 'title' => 'Connect your Google Ads account',              'desc' => 'Link your existing account or the agent creates one. Audits your current campaigns and identifies waste immediately.' ],
        [ 'num' => '02', 'title' => "Set your monthly budget and $trade service area", 'desc' => "Tell the agent your budget, your trade, and the ZIP codes you serve. No keyword research required on your end." ],
        [ 'num' => '03', 'title' => 'AI takes over — optimize, test, report',       'desc' => "The agent monitors campaigns hourly, runs A/B tests, blocks wasted spend, and sends weekly summaries of your $trade leads." ],
    ];
    $features = [
        "Bid optimization for $trade keywords 24/7",
        "Keyword discovery specific to $trade services",
        'Negative keyword automation — block irrelevant traffic',
        "Ad copy generation tailored to $trade and your area",
        'Budget allocation to highest-converting campaigns',
        'Call tracking and lead attribution by keyword',
    ];
}
?>

<!-- Hero -->
<section class="seo-hero">
    <div class="container">
        <div class="seo-hero__inner">
            <p class="seo-hero__breadcrumb">
                <a href="<?php echo esc_url( home_url( '/' . $product_slug ) ); ?>"><?php echo esc_html( $product ); ?> Agent</a>
                &rsaquo; <?php echo esc_html( $trade ); ?>
            </p>
            <h1><?php echo esc_html( $hero_h1 ); ?></h1>
            <p><?php echo esc_html( $hero_sub ); ?></p>
            <div class="seo-hero__actions">
                <a href="<?php echo esc_url( revforge_app_url() . 'register?agent=' . rawurlencode( $product_slug ) . '&trade=' . rawurlencode( strtolower( $trade ) ) ); ?>" class="btn btn-primary btn-lg">Start Free Trial</a>
                <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline-white btn-lg">See Pricing</a>
            </div>
        </div>
    </div>
</section>

<!-- Stats -->
<section class="seo-stats">
    <div class="container">
        <div class="seo-stats__grid">
            <div class="seo-stat">
                <span class="seo-stat__val"><?php echo esc_html( $stat1_val ); ?></span>
                <span class="seo-stat__label"><?php echo esc_html( $stat1_label ); ?></span>
            </div>
            <div class="seo-stat">
                <span class="seo-stat__val"><?php echo esc_html( $stat2_val ); ?></span>
                <span class="seo-stat__label"><?php echo esc_html( $stat2_label ); ?></span>
            </div>
            <div class="seo-stat">
                <span class="seo-stat__val"><?php echo esc_html( $stat3_val ); ?></span>
                <span class="seo-stat__label"><?php echo esc_html( $stat3_label ); ?></span>
            </div>
        </div>
    </div>
</section>

<!-- How it works -->
<section class="seo-how">
    <div class="container">
        <div class="section-header">
            <span class="section-eyebrow">How it works</span>
            <h2>Up and running in days, not weeks</h2>
        </div>
        <div class="how-steps">
            <?php foreach ( $steps as $step ) : ?>
            <div class="how-step">
                <span class="how-step__num"><?php echo esc_html( $step['num'] ); ?></span>
                <div class="how-step__title"><?php echo esc_html( $step['title'] ); ?></div>
                <p class="how-step__desc"><?php echo esc_html( $step['desc'] ); ?></p>
            </div>
            <?php endforeach; ?>
        </div>
    </div>
</section>

<!-- Features -->
<section class="seo-features">
    <div class="container">
        <div class="section-header">
            <span class="section-eyebrow">What you get</span>
            <h2><?php echo esc_html( "$product for $trade_pl" ); ?></h2>
        </div>
        <div class="product-features-list" style="max-width:860px;margin:0 auto">
            <?php foreach ( $features as $feat ) : ?>
            <div class="product-feature-item">
                <div class="product-feature-item__icon">
                    <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3" aria-hidden="true" style="display:inline"><polyline points="20 6 9 17 4 12"/></svg>
                </div>
                <div>
                    <div class="product-feature-item__title"><?php echo esc_html( $feat ); ?></div>
                </div>
            </div>
            <?php endforeach; ?>
        </div>
    </div>
</section>

<!-- FAQ -->
<?php if ( ! empty( $faqs ) ) : ?>
<section class="seo-faq">
    <div class="container">
        <div class="section-header">
            <span class="section-eyebrow">FAQ</span>
            <h2><?php echo esc_html( "$product questions from $trade_pl" ); ?></h2>
        </div>
        <div class="faq-list">
            <?php foreach ( $faqs as $faq ) : ?>
            <div class="faq-item">
                <button class="faq-q"><?php echo esc_html( $faq['q'] ); ?></button>
                <div class="faq-a"><?php echo esc_html( $faq['a'] ); ?></div>
            </div>
            <?php endforeach; ?>
        </div>
    </div>
</section>
<?php endif; ?>

<!-- CTA -->
<section class="seo-cta">
    <div class="container">
        <h2><?php echo esc_html( $cta_h2 ); ?></h2>
        <p>14 days free. No credit card. The agent starts working the same day.</p>
        <a href="<?php echo esc_url( revforge_app_url() . 'register?agent=' . rawurlencode( $product_slug ) . '&trade=' . rawurlencode( strtolower( $trade ) ) ); ?>" class="btn btn-primary btn-lg">Start Free &mdash; No Credit Card</a>
    </div>
</section>

<!-- FAQ accordion JS (inline, no extra file) -->
<script>
(function(){
    document.querySelectorAll('.faq-q').forEach(function(btn){
        btn.addEventListener('click', function(){
            var item = this.closest('.faq-item');
            item.classList.toggle('open');
        });
    });
})();
</script>

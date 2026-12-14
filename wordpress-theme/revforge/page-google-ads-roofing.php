<?php
/* Template Name: SEO – Google Ads for Roofing */
$seo = [
    'trade'        => 'Roofing',
    'trade_pl'     => 'roofing contractors',
    'product'      => 'Google Ads',
    'product_slug' => 'google-ads',
    'hero_h1'      => 'Google Ads for Roofing Contractors',
    'hero_sub'     => 'Storm season or not — AI-managed Google Ads that keep your roofing business at the top of local search.',
    'stat1_val'    => '$45',
    'stat1_label'  => 'avg. cost per roofing lead',
    'stat2_val'    => '2.9×',
    'stat2_label'  => 'more leads in 90 days',
    'stat3_val'    => '48 hrs',
    'stat3_label'  => 'from signup to live campaigns',
    'faqs'         => [
        ['q' => 'How should roofers adjust their Google Ads after a storm?', 'a' => 'Grittie\'s agent detects weather events and can surge bids on storm-related searches like "emergency roof repair" and "hail damage roofer" within hours, capturing leads when demand peaks.'],
        ['q' => 'Should roofing contractors target insurance claim keywords?', 'a' => 'Insurance claim traffic (like "roof insurance claim help") can be valuable, but it attracts different intent than direct-hire searches. Grittie separates these audiences and allocates budget based on which converts to booked jobs in your market.'],
        ['q' => 'What is a good cost per lead for roofing Google Ads?', 'a' => 'Roofing leads typically range from $35–$80 depending on market. With an average job value of $8,000+, even a $60 CPL delivers strong ROI. Grittie optimizes toward your actual CPL target, not generic benchmarks.'],
    ],
    'cta_h2'       => 'Start booking more roofing jobs this week',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

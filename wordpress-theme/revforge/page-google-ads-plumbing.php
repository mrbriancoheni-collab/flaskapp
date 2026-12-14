<?php
/* Template Name: SEO – Google Ads for Plumbing */
$seo = [
    'trade'        => 'Plumbing',
    'trade_pl'     => 'plumbing contractors',
    'product'      => 'Google Ads',
    'product_slug' => 'google-ads',
    'hero_h1'      => 'Google Ads for Plumbing Contractors',
    'hero_sub'     => 'More emergency calls and scheduled jobs — AI campaigns that target the homeowners searching for a plumber right now.',
    'stat1_val'    => '$24',
    'stat1_label'  => 'avg. cost per plumbing lead',
    'stat2_val'    => '2.8×',
    'stat2_label'  => 'more leads in 90 days',
    'stat3_val'    => '7 days',
    'stat3_label'  => 'to first optimized campaign',
    'faqs'         => [
        ['q' => 'What is the best Google Ads strategy for plumbers?', 'a' => 'The highest-converting plumbing campaigns separate emergency services (burst pipes, flooding) from scheduled jobs (water heater install, repiping). Grittie\'s agent runs both simultaneously and allocates budget toward whichever is converting better that day.'],
        ['q' => 'How do I target the right area for my plumbing business?', 'a' => 'Grittie uses radius targeting and ZIP code exclusions to focus spend in your actual service area, reducing wasted clicks from customers you can\'t serve.'],
        ['q' => 'How much should a plumber spend on Google Ads?', 'a' => 'Most plumbing businesses start between $400–$1,200/mo. Emergency plumbing keywords are competitive in metro areas; Grittie\'s AI prioritizes high-intent searches that lead to booked jobs.'],
    ],
    'cta_h2'       => 'Start filling your plumbing schedule today',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

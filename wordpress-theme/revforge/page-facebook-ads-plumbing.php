<?php
/* Template Name: SEO – Facebook Ads for Plumbing */
$seo = [
    'trade'        => 'Plumbing',
    'trade_pl'     => 'plumbing contractors',
    'product'      => 'Facebook Ads',
    'product_slug' => 'facebook-ads',
    'hero_h1'      => 'Facebook Ads for Plumbing Contractors',
    'hero_sub'     => 'Stay top of mind in your service area — AI-managed Facebook and Instagram ads that bring in scheduled jobs and build long-term customer relationships.',
    'stat1_val'    => '$21',
    'stat1_label'  => 'avg. cost per plumbing social lead',
    'stat2_val'    => '8×',
    'stat2_label'  => 'audience reach vs. search alone',
    'stat3_val'    => '24 hrs',
    'stat3_label'  => 'to first campaigns live',
    'faqs'         => [
        ['q' => 'What types of plumbing jobs convert best from Facebook Ads?', 'a' => 'Scheduled services like water heater replacement, repiping, and bathroom remodels convert well on Facebook because they are planned purchases. Grittie targets homeowners with older homes and higher home values for maximum job size.'],
        ['q' => 'Should plumbers use Facebook Ads or Google Ads?', 'a' => 'Both serve different purposes. Google captures demand that already exists (someone searching for a plumber now). Facebook creates demand — building awareness with homeowners before they need you. Grittie manages both agents on one platform.'],
        ['q' => 'How much should a plumbing company spend on Facebook Ads?', 'a' => 'Most plumbing businesses start with $300–$800/mo on Facebook. Grittie\'s agent optimizes continuously so your budget shifts to the audiences and placements generating real service calls.'],
    ],
    'cta_h2'       => 'Start building your plumbing pipeline on social',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

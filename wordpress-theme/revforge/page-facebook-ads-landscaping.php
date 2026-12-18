<?php
/* Template Name: SEO – Facebook Ads for Landscaping */
$seo = [
    'trade'        => 'Landscaping',
    'trade_pl'     => 'landscaping companies',
    'product'      => 'Facebook Ads',
    'product_slug' => 'facebook-ads',
    'hero_h1'      => 'Facebook Ads for Landscaping Companies',
    'hero_sub'     => 'Show off your work where homeowners spend their time — AI-managed Facebook and Instagram ads that fill your calendar with design installs and recurring maintenance.',
    'stat1_val'    => '$16',
    'stat1_label'  => 'avg. cost per landscaping social lead',
    'stat2_val'    => '10×',
    'stat2_label'  => 'audience reach vs. search alone',
    'stat3_val'    => '24 hrs',
    'stat3_label'  => 'to first campaigns live',
    'faqs'         => [
        ['q' => 'What landscaping services work best on Facebook Ads?', 'a' => 'High-ticket design installs, hardscaping projects, and outdoor living spaces convert well because homeowners are inspired by visual content. Maintenance agreements and spring cleanups also do well with neighborhood-targeted campaigns.'],
        ['q' => 'How should landscapers use Instagram for ads?', 'a' => 'Grittie runs Instagram campaigns featuring your project photos in Reels and Stories — the most visual format for showing landscaping transformations. It automatically tests which creative and format drives the most inquiries.'],
        ['q' => 'Can Facebook Ads help landscapers get more maintenance contracts?', 'a' => 'Yes — Grittie targets homeowners with existing lawn care by season, using special pricing for annual maintenance packages and promoting your service agreements during the high-intent spring planning period.'],
    ],
    'cta_h2'       => 'Start filling your landscaping calendar on social',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

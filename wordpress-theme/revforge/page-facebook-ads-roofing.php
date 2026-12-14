<?php
/* Template Name: SEO – Facebook Ads for Roofing */
$seo = [
    'trade'        => 'Roofing',
    'trade_pl'     => 'roofing contractors',
    'product'      => 'Facebook Ads',
    'product_slug' => 'facebook-ads',
    'hero_h1'      => 'Facebook Ads for Roofing Contractors',
    'hero_sub'     => 'Build your roofing brand in every neighborhood you serve — AI-managed Facebook and Instagram ads that generate leads year-round.',
    'stat1_val'    => '$38',
    'stat1_label'  => 'avg. cost per roofing social lead',
    'stat2_val'    => '11×',
    'stat2_label'  => 'audience reach vs. search alone',
    'stat3_val'    => '24 hrs',
    'stat3_label'  => 'to first campaigns live',
    'faqs'         => [
        ['q' => 'How can roofers use Facebook Ads to get more storm leads?', 'a' => 'Grittie\'s agent can surge Facebook campaigns in targeted ZIP codes after a hail or wind event, reaching homeowners with storm damage awareness ads before competitors knock on their door.'],
        ['q' => 'What roofing ad creative works best on Facebook?', 'a' => 'Before/after photos, drone footage of completed projects, customer reviews, and financing offers all perform well. Grittie tests creative formats automatically and allocates budget to what\'s generating real leads.'],
        ['q' => 'Should roofing companies run Facebook Ads year-round?', 'a' => 'Yes — Grittie keeps campaigns running year-round, using off-season periods to build brand awareness and retargeting lists so you have a warm audience ready when spring and storm season hit.'],
    ],
    'cta_h2'       => 'Start building your roofing pipeline on social',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

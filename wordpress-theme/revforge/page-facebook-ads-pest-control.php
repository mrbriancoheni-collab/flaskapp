<?php
/* Template Name: SEO – Facebook Ads for Pest Control */
$seo = [
    'trade'        => 'Pest Control',
    'trade_pl'     => 'pest control companies',
    'product'      => 'Facebook Ads',
    'product_slug' => 'facebook-ads',
    'hero_h1'      => 'Facebook Ads for Pest Control Companies',
    'hero_sub'     => 'Sign up more recurring contracts and seasonal service agreements — AI-managed social ads that build your pest control brand in every neighborhood you serve.',
    'stat1_val'    => '$18',
    'stat1_label'  => 'avg. cost per pest control social lead',
    'stat2_val'    => '9×',
    'stat2_label'  => 'audience reach vs. search alone',
    'stat3_val'    => '24 hrs',
    'stat3_label'  => 'to first campaigns live',
    'faqs'         => [
        ['q' => 'What pest control services convert best on Facebook Ads?', 'a' => 'Seasonal services and recurring contract offers — spring ant/termite prevention, mosquito control, and quarterly service plans — perform especially well because homeowners plan ahead for preventive treatments.'],
        ['q' => 'How do I use Facebook Ads to get more recurring pest control customers?', 'a' => 'Grittie builds lookalike audiences from your best recurring customers and runs campaigns promoting your annual or quarterly service plans, using special offers to convert one-time customers into contracts.'],
        ['q' => 'Can I target new homeowners for pest control on Facebook?', 'a' => 'Yes — Grittie can build custom audiences of recent home buyers in your service area, a highly receptive group for first-time pest inspections and long-term service contracts.'],
    ],
    'cta_h2'       => 'Start signing more pest control contracts on social',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

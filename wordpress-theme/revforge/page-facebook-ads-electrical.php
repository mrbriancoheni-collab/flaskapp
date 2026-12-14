<?php
/* Template Name: SEO – Facebook Ads for Electrical */
$seo = [
    'trade'        => 'Electrical',
    'trade_pl'     => 'electrical contractors',
    'product'      => 'Facebook Ads',
    'product_slug' => 'facebook-ads',
    'hero_h1'      => 'Facebook Ads for Electrical Contractors',
    'hero_sub'     => 'EV chargers, panel upgrades, smart home installs — reach homeowners planning their next big electrical project on Facebook and Instagram.',
    'stat1_val'    => '$34',
    'stat1_label'  => 'avg. cost per electrical social lead',
    'stat2_val'    => '9×',
    'stat2_label'  => 'audience reach vs. search alone',
    'stat3_val'    => '24 hrs',
    'stat3_label'  => 'to first campaigns live',
    'faqs'         => [
        ['q' => 'What electrical services should I advertise on Facebook?', 'a' => 'High-ticket planned projects work best on Facebook — panel upgrades, EV charger installation, whole-home rewiring, and smart home systems. Grittie targets homeowners with new EVs, recently purchased homes, and high-income demographics.'],
        ['q' => 'How do I target EV charger customers on Facebook?', 'a' => 'Grittie builds custom audiences of Facebook users who follow EV brands, recently purchased EVs, or live in neighborhoods with high EV adoption — getting your EVSE installation ads in front of exactly the right homeowners.'],
        ['q' => 'Can Facebook Ads help electricians get more commercial work?', 'a' => 'Yes — Grittie can build B2B audiences of business owners and property managers in your area, running campaigns specifically for commercial electrical services separate from your residential campaigns.'],
    ],
    'cta_h2'       => 'Start reaching high-value electrical customers on social',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

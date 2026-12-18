<?php
/* Template Name: SEO – Facebook Ads for HVAC */
$seo = [
    'trade'        => 'HVAC',
    'trade_pl'     => 'HVAC contractors',
    'product'      => 'Facebook Ads',
    'product_slug' => 'facebook-ads',
    'hero_h1'      => 'Facebook Ads for HVAC Contractors',
    'hero_sub'     => 'Reach homeowners before they need emergency service — AI-powered Facebook and Instagram campaigns that build your HVAC brand in every neighborhood you serve.',
    'stat1_val'    => '$28',
    'stat1_label'  => 'avg. cost per HVAC social lead',
    'stat2_val'    => '10×',
    'stat2_label'  => 'audience reach vs. search alone',
    'stat3_val'    => '24 hrs',
    'stat3_label'  => 'to first campaigns live',
    'faqs'         => [
        ['q' => 'Do Facebook Ads work for HVAC companies?', 'a' => 'Yes — especially for planned work like system replacements and maintenance agreements. Facebook lets you target homeowners by home age, income, and neighborhood, reaching people before they even start searching.'],
        ['q' => 'What HVAC ads perform best on Facebook and Instagram?', 'a' => 'Seasonal promotions (AC tune-up specials, furnace check deals), before/after results, and trust-building content (reviews, team photos) convert well. Grittie\'s agent tests formats automatically and shifts budget to what works.'],
        ['q' => 'Can I retarget HVAC website visitors on Facebook?', 'a' => 'Yes — Grittie\'s agent installs the Meta pixel and builds retargeting audiences from your website visitors, re-engaging homeowners who browsed your services but didn\'t call.'],
    ],
    'cta_h2'       => 'Start reaching HVAC homeowners on social today',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

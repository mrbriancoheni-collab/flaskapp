<?php
/* Template Name: SEO – Website for Roofing */
$seo = [
    'trade'        => 'Roofing',
    'trade_pl'     => 'roofing contractors',
    'product'      => 'Website',
    'product_slug' => 'website',
    'hero_h1'      => 'Roofing Contractor Websites Built for Local SEO',
    'hero_sub'     => 'An AI-built roofing website that ranks for storm damage, replacement, and repair searches — turning local traffic into booked jobs.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local Google rankings in 60 days',
    'stat2_val'    => '< 2s',
    'stat2_label'  => 'page load time',
    'stat3_val'    => '48 hrs',
    'stat3_label'  => 'from signup to live site',
    'faqs'         => [
        ['q' => 'What pages should a roofing website have for local SEO?', 'a' => 'Dedicated pages for roof replacement, storm damage repair, roof inspection, gutters, and insurance claims — plus city and neighborhood pages for every area you serve. Grittie generates optimized copy for each page automatically.'],
        ['q' => 'How do I rank my roofing website after a storm?', 'a' => 'Grittie\'s agent can quickly publish storm-specific landing pages targeting your city and storm type, capturing searches from homeowners who just experienced damage before competitors can react.'],
        ['q' => 'Do roofing websites need financing information to convert?', 'a' => 'Yes — roofing is a large purchase and financing information increases conversion rates significantly. Grittie\'s agent includes financing sections on relevant pages and updates them when your terms change.'],
    ],
    'cta_h2'       => 'Get your roofing website live in 48 hours',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

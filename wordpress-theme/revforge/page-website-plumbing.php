<?php
/* Template Name: SEO – Website for Plumbing */
$seo = [
    'trade'        => 'Plumbing',
    'trade_pl'     => 'plumbing contractors',
    'product'      => 'Website',
    'product_slug' => 'website',
    'hero_h1'      => 'Plumbing Contractor Websites Built for Local SEO',
    'hero_sub'     => 'An AI-built plumbing website that ranks for emergency and scheduled searches, loads fast, and turns visitors into calls.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local Google rankings in 60 days',
    'stat2_val'    => '< 2s',
    'stat2_label'  => 'page load time',
    'stat3_val'    => '48 hrs',
    'stat3_label'  => 'from signup to live site',
    'faqs'         => [
        ['q' => 'What pages should a plumber\'s website have?', 'a' => 'Essential plumbing website pages include emergency plumbing, drain cleaning, water heater repair/installation, repiping, and service area pages for every city and neighborhood you serve. Grittie builds and SEO-optimizes each page.'],
        ['q' => 'How do I rank my plumbing website for emergency searches?', 'a' => 'Emergency plumbing keywords ("plumber near me," "emergency plumber [city]") require fast load times, clear click-to-call buttons, and content that signals authority and availability. Grittie\'s agent optimizes all three.'],
        ['q' => 'What makes a plumbing website convert visitors into calls?', 'a' => 'Prominent phone numbers, trust signals (licenses, reviews, years in business), fast load time, and service-area pages that match the visitor\'s city. Grittie\'s agent monitors conversion rates and updates the site to improve them.'],
    ],
    'cta_h2'       => 'Get your plumbing website live in 48 hours',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

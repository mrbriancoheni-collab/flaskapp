<?php
/* Template Name: SEO – Website for Electrical */
$seo = [
    'trade'        => 'Electrical',
    'trade_pl'     => 'electrical contractors',
    'product'      => 'Website',
    'product_slug' => 'website',
    'hero_h1'      => 'Electrical Contractor Websites Built for Local SEO',
    'hero_sub'     => 'An AI-built electrical website that ranks for panel upgrades, EV chargers, and emergency services — across every city you serve.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local Google rankings in 60 days',
    'stat2_val'    => '< 2s',
    'stat2_label'  => 'page load time',
    'stat3_val'    => '48 hrs',
    'stat3_label'  => 'from signup to live site',
    'faqs'         => [
        ['q' => 'What pages should an electrician\'s website have for SEO?', 'a' => 'Dedicated pages for panel upgrade, EV charger installation, electrical inspection, rewiring, and emergency electrical — plus city-specific landing pages for every area you serve. Grittie builds all of these with optimized local copy.'],
        ['q' => 'How do I rank my electrical business for EV charger installation searches?', 'a' => 'EV charger installation is a growing, relatively low-competition keyword. A dedicated page with the right local signals, schema markup, and service details can rank quickly. Grittie\'s agent creates and optimizes this page from day one.'],
        ['q' => 'How important is page speed for electrical contractor websites?', 'a' => 'Critical — over 70% of trade searches happen on mobile. A slow site loses leads to competitors. Grittie builds mobile-first with sub-2-second load targets baked in.'],
    ],
    'cta_h2'       => 'Get your electrical website live in 48 hours',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

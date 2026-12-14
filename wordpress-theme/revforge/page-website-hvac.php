<?php
/* Template Name: SEO – Website for HVAC */
$seo = [
    'trade'        => 'HVAC',
    'trade_pl'     => 'HVAC contractors',
    'product'      => 'Website',
    'product_slug' => 'website',
    'hero_h1'      => 'HVAC Contractor Websites Built for Local SEO',
    'hero_sub'     => 'An AI-built HVAC website that ranks in every city you serve, loads in under 2 seconds, and converts visitors into booked service calls.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local Google rankings in 60 days',
    'stat2_val'    => '< 2s',
    'stat2_label'  => 'page load time',
    'stat3_val'    => '48 hrs',
    'stat3_label'  => 'from signup to live site',
    'faqs'         => [
        ['q' => 'What should an HVAC website include for local SEO?', 'a' => 'Essential HVAC SEO pages include individual service pages (AC repair, furnace replacement, heat pump installation), city/neighborhood service area pages, and an about page with local trust signals. Grittie builds all of these automatically.'],
        ['q' => 'How long does it take to rank an HVAC website on Google?', 'a' => 'With properly optimized local pages, most HVAC websites start seeing ranking improvements in 30–60 days. Grittie\'s agent keeps the site fresh with seasonal content updates that maintain and improve rankings over time.'],
        ['q' => 'Do I need a separate landing page for each HVAC service?', 'a' => 'Yes — dedicated pages for AC repair, heating installation, maintenance plans, and emergency service each rank better than a single page trying to cover everything. Grittie generates and optimizes each page individually.'],
    ],
    'cta_h2'       => 'Get your HVAC website live in 48 hours',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

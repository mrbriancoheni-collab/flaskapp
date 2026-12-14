<?php
/* Template Name: SEO – Website for Landscaping */
$seo = [
    'trade'        => 'Landscaping',
    'trade_pl'     => 'landscaping companies',
    'product'      => 'Website',
    'product_slug' => 'website',
    'hero_h1'      => 'Landscaping Company Websites Built for Local SEO',
    'hero_sub'     => 'An AI-built landscaping website with stunning project galleries, local SEO pages for every city you serve, and booking forms that convert.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local Google rankings in 60 days',
    'stat2_val'    => '< 2s',
    'stat2_label'  => 'page load time',
    'stat3_val'    => '48 hrs',
    'stat3_label'  => 'from signup to live site',
    'faqs'         => [
        ['q' => 'What makes a landscaping website rank well on Google?', 'a' => 'Service-specific pages (lawn care, hardscaping, design installs, irrigation) combined with city-level service area pages drive the most organic traffic. Grittie builds each with optimized copy, schema markup, and fast load times.'],
        ['q' => 'Should landscaping websites have a project gallery?', 'a' => 'Absolutely — project photos are the #1 trust signal for landscaping customers. Grittie\'s agent includes a gallery section built for fast loading and mobile display, with schema markup that gets images into Google search results.'],
        ['q' => 'How do I rank my landscaping website for multiple cities?', 'a' => 'Create individual service area pages for each city with locally relevant content — not just the city name swapped in. Grittie generates unique, optimized copy for each location page, avoiding duplicate content penalties.'],
    ],
    'cta_h2'       => 'Get your landscaping website live in 48 hours',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

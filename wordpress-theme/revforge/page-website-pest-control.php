<?php
/* Template Name: SEO – Website for Pest Control */
$seo = [
    'trade'        => 'Pest Control',
    'trade_pl'     => 'pest control companies',
    'product'      => 'Website',
    'product_slug' => 'website',
    'hero_h1'      => 'Pest Control Websites Built for Local SEO',
    'hero_sub'     => 'An AI-built pest control website that ranks for every pest and every city you serve — converting visitors into service agreements.',
    'stat1_val'    => 'Top 3',
    'stat1_label'  => 'local Google rankings in 60 days',
    'stat2_val'    => '< 2s',
    'stat2_label'  => 'page load time',
    'stat3_val'    => '48 hrs',
    'stat3_label'  => 'from signup to live site',
    'faqs'         => [
        ['q' => 'What pages should a pest control website have?', 'a' => 'Dedicated pages for each pest (ants, termites, bed bugs, rodents, mosquitoes) plus service area pages for every city and neighborhood you cover. Grittie builds and ranks each page separately for maximum search visibility.'],
        ['q' => 'How do I rank my pest control website for termite searches?', 'a' => 'Termite-related searches are high-intent and high-value. A dedicated termite inspection and treatment page with local signals, schema markup, and detailed service information ranks well. Grittie creates and optimizes this page from day one.'],
        ['q' => 'How often should a pest control website be updated?', 'a' => 'Seasonally — pest activity and customer searches shift throughout the year. Grittie\'s agent automatically refreshes content to target mosquito and ant searches in spring/summer and rodent content in fall/winter.'],
    ],
    'cta_h2'       => 'Get your pest control website live in 48 hours',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

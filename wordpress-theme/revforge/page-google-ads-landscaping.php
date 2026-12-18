<?php
/* Template Name: SEO – Google Ads for Landscaping */
$seo = [
    'trade'        => 'Landscaping',
    'trade_pl'     => 'landscaping companies',
    'product'      => 'Google Ads',
    'product_slug' => 'google-ads',
    'hero_h1'      => 'Google Ads for Landscaping Companies',
    'hero_sub'     => 'Lawn care, hardscaping, design installs — AI-powered Google Ads that bring in the jobs with the best margins.',
    'stat1_val'    => '$19',
    'stat1_label'  => 'avg. cost per landscaping lead',
    'stat2_val'    => '3.1×',
    'stat2_label'  => 'more leads in 90 days',
    'stat3_val'    => '7 days',
    'stat3_label'  => 'to first optimized campaign',
    'faqs'         => [
        ['q' => 'How should landscaping companies structure their Google Ads?', 'a' => 'Separate campaigns by service type work best — lawn maintenance, hardscape design, and seasonal cleanups attract different buyers at different price points. Grittie builds and manages each campaign independently.'],
        ['q' => 'What is the best time to run Google Ads for landscapers?', 'a' => 'Spring through fall drives the most volume, but Grittie\'s agent keeps campaigns running year-round, shifting budget toward snow removal or spring prep as seasons change to maintain a consistent lead flow.'],
        ['q' => 'How do I compete against larger landscaping companies on Google Ads?', 'a' => 'Target specific, high-intent terms that large companies overlook — neighborhood names, specific services, and long-tail searches. Grittie\'s AI finds these profitable niches in your market and captures them before competitors do.'],
    ],
    'cta_h2'       => 'Start growing your landscaping business today',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

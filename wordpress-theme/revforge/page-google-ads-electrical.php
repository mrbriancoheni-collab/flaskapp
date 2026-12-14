<?php
/* Template Name: SEO – Google Ads for Electrical */
$seo = [
    'trade'        => 'Electrical',
    'trade_pl'     => 'electrical contractors',
    'product'      => 'Google Ads',
    'product_slug' => 'google-ads',
    'hero_h1'      => 'Google Ads for Electrical Contractors',
    'hero_sub'     => 'Panel upgrades, EV chargers, emergency rewiring — AI campaigns that capture the jobs your team actually wants.',
    'stat1_val'    => '$38',
    'stat1_label'  => 'avg. cost per electrical lead',
    'stat2_val'    => '2.6×',
    'stat2_label'  => 'more leads in 90 days',
    'stat3_val'    => '10 days',
    'stat3_label'  => 'to first optimized campaign',
    'faqs'         => [
        ['q' => 'What Google Ads keywords work best for electricians?', 'a' => 'High-value electrical keywords include "panel upgrade near me," "EV charger installation," "electrical emergency," and "licensed electrician [city]." Grittie prioritizes keywords that bring in the jobs with the best margins.'],
        ['q' => 'Is Google Ads worth it for small electrical contractors?', 'a' => 'Yes — a single panel replacement or EV charger install can pay for a month of advertising. Grittie\'s AI keeps CPL low by blocking irrelevant searches and focusing on buyer-intent terms.'],
        ['q' => 'How competitive is Google Ads in the electrical industry?', 'a' => 'Competition varies by market. Grittie analyzes your local auction, identifies gaps, and positions your ads against the searches where you have the best chance of winning at a profitable cost.'],
    ],
    'cta_h2'       => 'Start winning more electrical jobs today',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

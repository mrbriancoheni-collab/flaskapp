<?php
/* Template Name: SEO – Google Ads for HVAC */
$seo = [
    'trade'        => 'HVAC',
    'trade_pl'     => 'HVAC contractors',
    'product'      => 'Google Ads',
    'product_slug' => 'google-ads',
    'hero_h1'      => 'Google Ads for HVAC Contractors',
    'hero_sub'     => 'Get more heating and cooling calls with AI campaigns that optimize themselves — no ad agency needed.',
    'stat1_val'    => '$31',
    'stat1_label'  => 'avg. cost per HVAC lead',
    'stat2_val'    => '3.2×',
    'stat2_label'  => 'more leads in 90 days',
    'stat3_val'    => '14 days',
    'stat3_label'  => 'to first optimized campaign',
    'faqs'         => [
        ['q' => 'How much should HVAC contractors spend on Google Ads?', 'a' => 'Most HVAC companies start with $500–$1,500/mo and scale seasonally. Grittie\'s AI ensures every dollar targets high-intent searches like "AC repair near me" and "emergency HVAC service."'],
        ['q' => 'What keywords work best for HVAC Google Ads?', 'a' => 'High-converting HVAC searches include emergency AC repair, furnace replacement, heat pump installation, and HVAC tune-up. Grittie identifies which terms actually book jobs in your market.'],
        ['q' => 'Can Grittie handle seasonal HVAC campaign changes?', 'a' => 'Yes — the agent automatically shifts budget toward cooling keywords in summer and heating in winter, based on historical data and local temperature trends.'],
    ],
    'cta_h2'       => 'Start getting more HVAC calls this week',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

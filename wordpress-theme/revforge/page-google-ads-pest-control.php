<?php
/* Template Name: SEO – Google Ads for Pest Control */
$seo = [
    'trade'        => 'Pest Control',
    'trade_pl'     => 'pest control companies',
    'product'      => 'Google Ads',
    'product_slug' => 'google-ads',
    'hero_h1'      => 'Google Ads for Pest Control Companies',
    'hero_sub'     => 'From termite inspections to emergency infestations — AI campaigns that fill your schedule with high-value service calls.',
    'stat1_val'    => '$22',
    'stat1_label'  => 'avg. cost per pest control lead',
    'stat2_val'    => '3.5×',
    'stat2_label'  => 'more leads in 90 days',
    'stat3_val'    => '7 days',
    'stat3_label'  => 'to first optimized campaign',
    'faqs'         => [
        ['q' => 'What pest control keywords get the most calls from Google Ads?', 'a' => 'Emergency searches like "exterminator near me," "bed bug treatment," and "termite inspection" generate the most immediate calls. Recurring service keywords like "quarterly pest control" attract customers with higher lifetime value.'],
        ['q' => 'How do I target pest control Google Ads seasonally?', 'a' => 'Grittie\'s agent adjusts bids and messaging seasonally — pushing ant and mosquito campaigns in spring/summer, rodent control in fall/winter — matching demand without manual campaign changes.'],
        ['q' => 'Is Google Ads effective for getting pest control recurring contracts?', 'a' => 'Yes — with the right keyword segmentation. Grittie separates one-time emergency searches from recurring-plan intent, allocates budget accordingly, and tracks which campaigns generate the most long-term customer value.'],
    ],
    'cta_h2'       => 'Start filling your pest control schedule today',
];
get_header();
get_template_part( 'template-parts/seo-trade-product', null, $seo );
get_footer();

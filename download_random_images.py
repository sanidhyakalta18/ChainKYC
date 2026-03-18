from icrawler.builtin import BingImageCrawler

crawler = BingImageCrawler(
    storage={'root_dir': 'data/pan_dataset/train/Not PAN Card'}
)

crawler.crawl(
    keyword='documents paper forms receipts',
    max_num=300
)





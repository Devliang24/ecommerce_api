#!/usr/bin/env python3
import asyncio
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import async_session_factory, engine
from app.models.category import Category
from app.models.product import Product
from app.models.review import Review
from app.models.order import Order, OrderItem
from app.models.user import User
from sqlalchemy import select


async def init_categories(session: AsyncSession):
    """初始化商品分类数据"""
    categories_data = [
        {"name": "电子产品", "description": "各类电子设备和配件"},
        {"name": "图书", "description": "各类图书和电子书"},
        {"name": "服装", "description": "男女服装和配饰"},
        {"name": "食品", "description": "各类食品和饮料"},
        {"name": "家居用品", "description": "家具和日常用品"},
        {"name": "运动户外", "description": "运动装备和户外用品"},
        {"name": "美妆个护", "description": "化妆品和个人护理产品"},
        {"name": "母婴用品", "description": "婴儿和儿童用品"}
    ]
    
    created_categories = {}
    for cat_data in categories_data:
        # 检查分类是否已存在
        result = await session.execute(
            select(Category).where(Category.name == cat_data["name"])
        )
        category = result.scalar_one_or_none()
        
        if not category:
            category = Category(**cat_data)
            session.add(category)
            await session.flush()
        
        created_categories[cat_data["name"]] = category
    
    await session.commit()
    return created_categories


async def init_products(session: AsyncSession, categories: dict):
    """初始化商品数据"""
    products_data = [
        # 电子产品
        {"name": "iPhone 15 Pro", "description": "苹果最新旗舰手机，钛金属设计", "price": 8999.00, "stock": 100, "category": "电子产品"},
        {"name": "MacBook Air M2", "description": "轻薄便携的苹果笔记本电脑", "price": 9499.00, "stock": 50, "category": "电子产品"},
        {"name": "AirPods Pro 2", "description": "主动降噪无线耳机", "price": 1899.00, "stock": 200, "category": "电子产品"},
        {"name": "iPad Pro 12.9", "description": "专业级平板电脑", "price": 8999.00, "stock": 30, "category": "电子产品"},
        {"name": "索尼WH-1000XM5", "description": "顶级降噪耳机", "price": 2599.00, "stock": 80, "category": "电子产品"},
        
        # 图书
        {"name": "Python编程：从入门到实践", "description": "适合初学者的Python编程书籍", "price": 89.00, "stock": 300, "category": "图书"},
        {"name": "算法导论", "description": "计算机科学经典教材", "price": 128.00, "stock": 150, "category": "图书"},
        {"name": "人类简史", "description": "尤瓦尔·赫拉利的畅销作品", "price": 68.00, "stock": 200, "category": "图书"},
        {"name": "三体全集", "description": "刘慈欣科幻巨著", "price": 158.00, "stock": 250, "category": "图书"},
        {"name": "原则", "description": "瑞·达利欧的生活与工作原则", "price": 98.00, "stock": 180, "category": "图书"},
        
        # 服装
        {"name": "优衣库男士T恤", "description": "纯棉圆领短袖", "price": 79.00, "stock": 500, "category": "服装"},
        {"name": "Nike运动鞋", "description": "Air Max系列跑鞋", "price": 899.00, "stock": 100, "category": "服装"},
        {"name": "Levi's牛仔裤", "description": "经典511修身款", "price": 599.00, "stock": 200, "category": "服装"},
        {"name": "阿迪达斯运动服套装", "description": "透气速干运动套装", "price": 499.00, "stock": 150, "category": "服装"},
        {"name": "ZARA女士连衣裙", "description": "夏季碎花连衣裙", "price": 299.00, "stock": 120, "category": "服装"},
        
        # 食品
        {"name": "进口咖啡豆", "description": "哥伦比亚精品咖啡豆1kg", "price": 168.00, "stock": 100, "category": "食品"},
        {"name": "有机蜂蜜", "description": "新西兰麦卢卡蜂蜜500g", "price": 288.00, "stock": 80, "category": "食品"},
        {"name": "日本清酒", "description": "獭祭清酒720ml", "price": 398.00, "stock": 50, "category": "食品"},
        {"name": "进口巧克力", "description": "瑞士莲黑巧克力礼盒", "price": 158.00, "stock": 150, "category": "食品"},
        {"name": "坚果礼盒", "description": "混合坚果礼盒装1kg", "price": 128.00, "stock": 200, "category": "食品"},
        
        # 家居用品
        {"name": "乳胶枕头", "description": "泰国进口天然乳胶枕", "price": 299.00, "stock": 100, "category": "家居用品"},
        {"name": "电动牙刷", "description": "飞利浦声波电动牙刷", "price": 399.00, "stock": 150, "category": "家居用品"},
        {"name": "空气净化器", "description": "小米空气净化器Pro", "price": 1299.00, "stock": 50, "category": "家居用品"},
        {"name": "智能台灯", "description": "米家LED智能台灯", "price": 179.00, "stock": 200, "category": "家居用品"},
        {"name": "收纳箱套装", "description": "透明塑料收纳箱5件套", "price": 99.00, "stock": 300, "category": "家居用品"},
        
        # 运动户外
        {"name": "瑜伽垫", "description": "加厚防滑瑜伽垫", "price": 89.00, "stock": 300, "category": "运动户外"},
        {"name": "登山背包", "description": "专业登山背包65L", "price": 599.00, "stock": 80, "category": "运动户外"},
        {"name": "跑步手表", "description": "佳明运动手表", "price": 2299.00, "stock": 50, "category": "运动户外"},
        {"name": "帐篷", "description": "户外双人帐篷", "price": 399.00, "stock": 100, "category": "运动户外"},
        {"name": "哑铃套装", "description": "可调节哑铃20kg套装", "price": 299.00, "stock": 150, "category": "运动户外"},
        
        # 美妆个护
        {"name": "SK-II神仙水", "description": "护肤精华露230ml", "price": 1299.00, "stock": 100, "category": "美妆个护"},
        {"name": "雅诗兰黛小棕瓶", "description": "抗老精华50ml", "price": 850.00, "stock": 150, "category": "美妆个护"},
        {"name": "香奈儿口红", "description": "丝绒唇膏", "price": 350.00, "stock": 200, "category": "美妆个护"},
        {"name": "戴森吹风机", "description": "Supersonic吹风机", "price": 2990.00, "stock": 50, "category": "美妆个护"},
        {"name": "欧莱雅面膜", "description": "玻尿酸面膜10片装", "price": 128.00, "stock": 300, "category": "美妆个护"},
        
        # 母婴用品
        {"name": "婴儿奶粉", "description": "爱他美3段奶粉800g", "price": 298.00, "stock": 200, "category": "母婴用品"},
        {"name": "纸尿裤", "description": "花王纸尿裤L号72片", "price": 128.00, "stock": 500, "category": "母婴用品"},
        {"name": "婴儿推车", "description": "轻便可折叠婴儿车", "price": 1299.00, "stock": 50, "category": "母婴用品"},
        {"name": "儿童积木", "description": "乐高经典创意积木", "price": 399.00, "stock": 150, "category": "母婴用品"},
        {"name": "婴儿湿巾", "description": "无香型婴儿湿巾80片*6包", "price": 89.00, "stock": 400, "category": "母婴用品"}
    ]
    
    for product_data in products_data:
        # 获取分类
        category = categories.get(product_data.pop("category"))
        if not category:
            continue
            
        # 检查商品是否已存在
        result = await session.execute(
            select(Product).where(Product.name == product_data["name"])
        )
        existing_product = result.scalar_one_or_none()
        
        if not existing_product:
            product = Product(**product_data, category_id=category.id)
            session.add(product)
    
    await session.commit()


async def main():
    """主函数：初始化商品数据"""
    print("开始初始化商品数据...")
    
    async with async_session_factory() as session:
        # 初始化分类
        print("初始化商品分类...")
        categories = await init_categories(session)
        print(f"成功创建 {len(categories)} 个分类")
        
        # 初始化商品
        print("初始化商品数据...")
        await init_products(session, categories)
        print("商品数据初始化完成")


if __name__ == "__main__":
    asyncio.run(main())
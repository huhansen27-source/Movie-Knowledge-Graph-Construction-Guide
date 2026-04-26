from pptx import Presentation
from pptx.util import Inches, Pt
import os


def create_presentation():
    # 创建一个新的PPT对象
    prs = Presentation()

    # 幻灯片数据字典：包含标题、正文要点(供展示)和演讲者备注(Speaker Notes)
    slides_data = [
        {
            "layout": 0,  # 封面布局
            "title": "MOVIE KNOWLEDGE GRAPH SYSTEM",
            "body": "SYS.VER // NEO4J & FASTAPI INTEGRATION\nAuthor: Hu Hansen",
            "notes": "Hello everyone. Today I will talk about my project. It is a movie knowledge graph system built with Neo4j and FastAPI."
        },
        {
            "layout": 1,  # 标题和内容布局
            "title": "PROJECT BACKGROUND",
            "body": "• LEGACY DB ISSUE: Hard to intuitively display the complex network of relationships between movies and their cast.\n• CORE OBJECTIVE: Establish a \"God's-eye view\" of the movie world for dynamic exploration.\n\n[提示：请在此处贴上论文 Figure 1 (系统整体架构图)]",
            "notes": "Traditional tables are not good for showing complex connections between movies and actors. I wanted to build a system where you can see everything clearly, like a God's-eye view."
        },
        {
            "layout": 1,
            "title": "TECHNOLOGY STACK",
            "body": "• DB // NEO4J: Native graph storage model (Cypher)\n• BACKEND // FASTAPI: High-performance ASGI framework\n• FRONTEND // ECHARTS 5.5: Force-directed physics simulation\n\n[提示：请在此处贴上论文 Figure 2 (OpenAPI 文档截图)]",
            "notes": "For the database, I used Neo4j because it is perfect for connected data. For the backend, I used Python with FastAPI. The frontend uses ECharts to make beautiful graphs."
        },
        {
            "layout": 1,
            "title": "DATABASE DESIGN",
            "body": "• Nodes (Entities):\n  - Movie (title, year...)\n  - Person (name)\n• Edges (Relationships):\n  - PARTICIPATED_IN (Properties: role, e.g., director, actor)\n\n[提示：请在此处贴上论文 Figure 3 (Neo4j Schema 本体图)]",
            "notes": "My database design is simple but powerful. We have two main nodes: Movies and Persons. They are connected by a relationship called 'participated in', which shows their roles."
        },
        {
            "layout": 1,
            "title": "UI & SMART SEARCH",
            "body": "• AESTHETICS: Dark Theme & Glassmorphism.\n• SMART LOGIC: Fuzzy keyword candidate pool to prevent graph explosion.\n\n[提示：请在此处贴上论文 Figure 4 & 5 (搜索界面图与消歧义面板)]",
            "notes": "The system looks modern with a dark theme and glass effects. If you search a fuzzy word, it won't crash. It gives you clear buttons to choose the right movie."
        },
        {
            "layout": 1,
            "title": "VISUAL GRAPH TOPOLOGY",
            "body": "• Neural Network Layout:\n  - Red node = TARGET MOVIE\n  - Blue nodes = CAST AND CREW\n• PHYSICS_ENGINE_ACTIVE: TRUE (Avoids overlaps)\n\n[提示：请在此处贴上论文 Figure 6 (基础图谱)]",
            "notes": "When you pick a movie, the graph looks like a neural network. The main movie is the red node in the center, and the actors or directors are the blue nodes."
        },
        {
            "layout": 1,
            "title": "DYNAMIC GRAPH ROAMING",
            "body": "• EXEC SEQUENCE: CLICK-TO-EXPAND\n  [1] Select Actor Node\n  [2] Fetching Backend Data...\n  [3] Inject Derivative Movies (Orange nodes)\n\n[提示：请在此处贴上论文 Figure 7 (展开了橙色扩展节点的图谱)]",
            "notes": "The best part is roaming. You can click on an actor to expand the graph in real-time. It will find other movies they are in. These new movies show up as orange nodes."
        },
        {
            "layout": 1,
            "title": "FUTURE PROSPECTS",
            "body": "• LLM_INTEGRATION (RAG): Utilize graph data as contextual grounding.\n• SMART_RECOMMENDATIONS: Generate personalized, natural language analyses.\n\n[提示：请在此处贴上 AI 概念图或配图]",
            "notes": "In the future, I want to add Large Language Models, like ChatGPT, to the backend. This will help the system give smart movie recommendations. Thank you for listening! Any questions?"
        }
    ]

    # 遍历数据生成幻灯片
    for i, slide_data in enumerate(slides_data):
        slide_layout = prs.slide_layouts[slide_data["layout"]]
        slide = prs.slides.add_slide(slide_layout)

        # 设置标题
        title = slide.shapes.title
        title.text = slide_data["title"]

        # 设置正文/副标题
        if slide_data["layout"] == 0:
            subtitle = slide.placeholders[1]
            subtitle.text = slide_data["body"]
        else:
            body_shape = slide.placeholders[1]
            tf = body_shape.text_frame
            tf.text = slide_data["body"]

        # 将演讲者备注写入幻灯片底部的 Notes 区域
        notes_slide = slide.notes_slide
        text_frame = notes_slide.notes_text_frame
        text_frame.text = "【直接朗读这段英文】\n\n" + slide_data["notes"]

    # 保存文件
    output_filename = "Movie_Knowledge_Graph_Presentation.pptx"
    prs.save(output_filename)
    print(f"✅ 生成成功！文件已保存为: {os.path.abspath(output_filename)}")
    print("提示：用 PowerPoint 打开该文件后，正文会显示要点，演讲稿会自动保存在幻灯片下方的【备注】栏中。")


if __name__ == '__main__':
    create_presentation()
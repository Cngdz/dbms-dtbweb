import streamlit as st
import requests
import pandas as pd
import plotly.express as px

# Cấu hình trang
st.set_page_config(page_title="ClassicModels Dashboard", layout="wide")
st.title("📊 ClassicModels Dashboard")

# 1. SIDEBAR - BỘ LỌC TÌM KIẾM
st.sidebar.header("Bộ lọc")

# Cải tiến: Cho phép chọn khoảng thời gian trên cùng 1 widget cho mượt mà
date_range = st.sidebar.date_input(
    "Chọn khoảng thời gian", 
    [pd.to_datetime("2003-01-01"), pd.to_datetime("2005-12-31")]
)

# Chỉ gọi API khi người dùng đã chọn đủ Từ ngày và Đến ngày
if len(date_range) == 2:
    start_date, end_date = date_range
    
    # Ép kiểu ngày tháng về chuỗi YYYY-MM-DD để truyền vào API chuẩn xác
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    @st.cache_data(show_spinner="Đang tải dữ liệu...")
    def load_data(start, end):
        url = f"http://localhost:8000/api/statistics?start_date={start}&end_date={end}"
        response = requests.get(url)
        if response.status_code == 200:
            return pd.DataFrame(response.json()["data"])
        return pd.DataFrame()

    df = load_data(start_str, end_str)

    if not df.empty:
        # Bộ lọc phụ (Dropdown Khách hàng)
        customers = st.sidebar.multiselect("Chọn Khách hàng", options=df["customerName"].unique())
        if customers:
            df = df[df["customerName"].isin(customers)]

        # --- TÍNH TOÁN VÀ HIỂN THỊ BIỂU ĐỒ ---
        total_revenue = df["revenue"].sum()
        total_orders = len(df)
        
        col1, col2 = st.columns(2)
        col1.metric("Tổng Doanh Thu ($)", f"{total_revenue:,.2f}")
        col2.metric("Số lượng mặt hàng đã bán", f"{df['quantity'].sum():,}")

        st.markdown("### 📈 Biểu đồ thống kê")
        chart_col1, chart_col2 = st.columns(2)
        
        with chart_col1:
            revenue_by_line = df.groupby("productLine")["revenue"].sum().reset_index()
            fig_pie = px.pie(revenue_by_line, values="revenue", names="productLine", title="Doanh thu theo Nhóm Sản phẩm")
            st.plotly_chart(fig_pie, use_container_width=True)

        with chart_col2:
            top_customers = df.groupby("customerName")["revenue"].sum().nlargest(10).reset_index()
            fig_bar = px.bar(top_customers, x="customerName", y="revenue", title="Top 10 Khách hàng đem lại doanh thu cao nhất")
            st.plotly_chart(fig_bar, use_container_width=True)

        st.markdown("### 🧮 Bảng Pivot Thống kê")
        pivot_df = pd.pivot_table(
            df, values='revenue', index=['customerName'], columns=['productLine'], aggfunc='sum', fill_value=0
        )
        st.dataframe(pivot_df, use_container_width=True)

        # ---------------------------------------------------------
        # CHATBOT HỎI ĐÁP NÂNG CẤP (Phân tích dữ liệu bằng Pandas)
        # ---------------------------------------------------------
        st.markdown("---")
        st.markdown("### 🤖 Trợ lý Phân tích Dữ liệu")

        if "messages" not in st.session_state:
            st.session_state.messages = []

        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if prompt := st.chat_input("Hỏi tôi: 'Tổng doanh thu', 'Sản phẩm bán chạy nhất', 'Khách hàng tốt nhất'..."):
            # Lưu câu hỏi của user
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # --- LOGIC XỬ LÝ CỦA BOT ---
            text = prompt.lower()
            response = "Xin lỗi, tôi chưa hiểu rõ ý bạn. Bạn có thể hỏi về: **Tổng doanh thu**, **Sản phẩm bán chạy**, hoặc **Khách hàng tốt nhất**."
            
            try:
                if "tổng doanh thu" in text or "tiền" in text:
                    response = f"💰 Dựa trên bộ lọc hiện tại, tổng doanh thu là **${total_revenue:,.2f}**."
                
                elif "sản phẩm" in text and ("bán chạy" in text or "nhiều nhất" in text or "top" in text):
                    top_prod = df.groupby("productName")["quantity"].sum().idxmax()
                    top_qty = df.groupby("productName")["quantity"].sum().max()
                    response = f"🏆 Sản phẩm được mua nhiều nhất là **{top_prod}** với tổng số **{top_qty:,}** đơn vị."
                
                elif "khách hàng" in text and ("top" in text or "tốt nhất" in text or "nhiều nhất" in text):
                    top_cus = df.groupby("customerName")["revenue"].sum().idxmax()
                    top_rev = df.groupby("customerName")["revenue"].sum().max()
                    response = f"👑 Khách hàng mang lại doanh thu cao nhất là **{top_cus}** (Đóng góp: **${top_rev:,.2f}**)."
                    
            except Exception as e:
                response = "Đã có lỗi xảy ra khi tôi phân tích dữ liệu, vui lòng thử lại."

            # Trả lời và lưu vào lịch sử
            with st.chat_message("assistant"):
                st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})

    else:
        st.warning("⚠️ Không có dữ liệu trong khoảng thời gian này. (Mẹo: CSDL mẫu chỉ có dữ liệu từ năm 2003 - 2005).")
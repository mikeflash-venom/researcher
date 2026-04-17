import os
import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI()

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],           # 生产环境请写具体域名
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

# ────────────────────────────────
# 数据模型
# ────────────────────────────────
class HealthLog(BaseModel):
    lick_count: int
    duration: float
    mood: str
    message: Optional[str] = None

    # 系统字段
    timestamp: str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status: str = "待回复"
    diagnosis: Optional[str] = None
    doctor_reply: Optional[str] = None
    doctor_reply_time: Optional[str] = None   # ★ 新增
    log_id: str = str(uuid.uuid4())

class DoctorReply(BaseModel):
    reply: str

# 模拟数据库
health_logs: List[HealthLog] = []

# ────────────────────────────────
# AI 诊断（示例规则）
# ────────────────────────────────
def generate_ai_diagnosis(log: HealthLog) -> str:
    if log.lick_count > 20 or log.duration > 10:
        return "可能存在过度舔毛行为，建议观察或咨询医生。"
    if log.mood in ["anxious", "depressed"] and log.lick_count > 10:
        return "情绪异常可能导致舔毛增加，建议关注猫咪心理健康。"
    return "当前数据正常，无明显异常。"

# ────────────────────────────────
# 路由
# ────────────────────────────────

# 显式处理预检
@app.options("/api/health_log")
async def options_health_log():
    return JSONResponse(status_code=200, content={})

# 主人端：提交日志
@app.post("/api/health_log")
async def submit_health_log(log: HealthLog):
    log.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log.log_id = str(uuid.uuid4())
    log.diagnosis = generate_ai_diagnosis(log)
    health_logs.append(log)
    return {"message": "健康日志提交成功", "log_id": log.log_id}

# 主人 & 医生端：获取所有日志
@app.get("/api/health_logs")
async def get_health_logs():
    return health_logs

# 医生端：仅获取“待回复”日志
@app.get("/api/new_cases")
async def get_new_cases():
    new_cases = [log for log in health_logs if log.status == "待回复"]
    return {"new_cases_count": len(new_cases), "new_cases": new_cases}

# 医生端：单条日志详情
@app.get("/api/case/{log_id}")
async def get_case_details(log_id: str):
    for log in health_logs:
        if log.log_id == log_id:
            return log
    raise HTTPException(status_code=404, detail="病例未找到")

# 医生端：提交回复
@app.post("/api/doctor_reply/{log_id}")
async def submit_doctor_reply(log_id: str, reply: DoctorReply):
    for log in health_logs:
        if log.log_id == log_id:
            log.doctor_reply = reply.reply
            log.status = "已回复"
            log.doctor_reply_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            return {
                "message": "回复提交成功",
                "log_id": log_id,
                "doctor_reply_time": log.doctor_reply_time,
            }
    raise HTTPException(status_code=404, detail="日志未找到")

# ────────────────────────────────
# 入口
# ────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=9000)

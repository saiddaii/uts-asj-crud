const express = require("express")
const axios = require("axios")
const cors = require("cors")

const app = express()

app.use(cors())
app.use(express.json())

const API = "http://192.168.0.167:8080"

app.get("/users", async(req,res)=>{
const r = await axios.get(API+"/users")
res.json(r.data)
})

app.listen(5000,()=>console.log("Backend running"))

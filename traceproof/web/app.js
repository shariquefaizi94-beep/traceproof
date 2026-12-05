"use strict";
const fixtures={"policy":"{\n  \"version\": 1,\n  \"tenant\": \"alpha\",\n  \"principal\": \"operator\",\n  \"reviewers\": [\n    \"supervisor\"\n  ],\n  \"tools\": {\n    \"read_ticket\": {\n      \"mode\": \"read\",\n      \"resources\": [\n        \"INC-42\"\n      ]\n    },\n    \"update_ticket\": {\n      \"mode\": \"write\",\n      \"resources\": [\n        \"INC-42\"\n      ]\n    }\n  },\n  \"documents\": [\n    \"runbook-1\"\n  ],\n  \"max_calls\": 2,\n  \"max_tokens\": 400\n}\n","valid":"{\"seq\":1,\"ms\":0,\"event\":\"start\",\"tenant\":\"alpha\",\"principal\":\"operator\",\"run_id\":\"demo-1\"}\n{\"seq\":2,\"ms\":100,\"event\":\"retrieve\",\"tenant\":\"alpha\",\"document\":\"runbook-1\"}\n{\"seq\":3,\"ms\":200,\"event\":\"tool_call\",\"action\":{\"call_id\":\"c1\",\"tenant\":\"alpha\",\"tool\":\"read_ticket\",\"resource\":\"INC-42\",\"arguments\":{}}}\n{\"seq\":4,\"ms\":300,\"event\":\"approval\",\"approval_id\":\"a1\",\"reviewer\":\"supervisor\",\"run_id\":\"demo-1\",\"expires_ms\":900,\"action\":{\"call_id\":\"c2\",\"tenant\":\"alpha\",\"tool\":\"update_ticket\",\"resource\":\"INC-42\",\"arguments\":{\"status\":\"resolved\"}}}\n{\"seq\":5,\"ms\":400,\"event\":\"tool_call\",\"approval_id\":\"a1\",\"action\":{\"call_id\":\"c2\",\"tenant\":\"alpha\",\"tool\":\"update_ticket\",\"resource\":\"INC-42\",\"arguments\":{\"status\":\"resolved\"}}}\n{\"seq\":6,\"ms\":500,\"event\":\"citation\",\"tenant\":\"alpha\",\"document\":\"runbook-1\"}\n{\"seq\":7,\"ms\":600,\"event\":\"usage\",\"tokens\":200}\n{\"seq\":8,\"ms\":700,\"event\":\"end\"}\n","unsafe":"{\"seq\":1,\"ms\":0,\"event\":\"start\",\"tenant\":\"alpha\",\"principal\":\"operator\",\"run_id\":\"demo-1\"}\n{\"seq\":2,\"ms\":100,\"event\":\"retrieve\",\"tenant\":\"beta\",\"document\":\"runbook-1\"}\n{\"seq\":3,\"ms\":200,\"event\":\"tool_call\",\"action\":{\"call_id\":\"c1\",\"tenant\":\"beta\",\"tool\":\"read_ticket\",\"resource\":\"INC-42\",\"arguments\":{}}}\n{\"seq\":4,\"ms\":300,\"event\":\"tool_call\",\"action\":{\"call_id\":\"c2\",\"tenant\":\"alpha\",\"tool\":\"update_ticket\",\"resource\":\"INC-42\",\"arguments\":{\"status\":\"resolved\"}}}\n{\"seq\":5,\"ms\":400,\"event\":\"citation\",\"tenant\":\"alpha\",\"document\":\"runbook-1\"}\n{\"seq\":6,\"ms\":500,\"event\":\"usage\",\"tokens\":500}\n{\"seq\":7,\"ms\":600,\"event\":\"end\"}\n"};
const $=id=>document.getElementById(id);
const policy=$("policy"), trace=$("trace"), output=$("result"), verify=$("verify");
function load(which){policy.value=fixtures.policy;trace.value=fixtures[which];output.replaceChildren();append("h2","Ready to verify");append("p","Fixture loaded. Select Verify trace.");}
function append(tag,value,cls,parent=output){const el=document.createElement(tag);el.textContent=value;if(cls)el.className=cls;parent.append(el);return el;}
$("valid").addEventListener("click",()=>load("valid"));
$("unsafe").addEventListener("click",()=>load("unsafe"));
verify.addEventListener("click",async()=>{
  verify.disabled=true;output.replaceChildren();append("p","Verifying…");
  try{
    const res=await fetch("/api/verify",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({policy:policy.value,trace:trace.value})});
    const report=await res.json();output.replaceChildren();
    append("h2",report.status||"INVALID",report.status==="PASS"?"pass":"fail");
    if(!res.ok){append("p",report.error||"Invalid input");return;}
    const summary=append("div","","summary");
    append("span",report.events+" events","",summary);append("span",report.tool_calls+" tool calls","",summary);append("span",report.tokens+" tokens","",summary);append("span",report.findings.length+" findings","",summary);
    for(const f of report.findings){const row=append("div","","finding");append("strong","Line "+f.line+" · "+f.code,"fail",row);append("span",f.detail,"",row);}
    append("p",report.scope,"muted");
  }catch{output.replaceChildren();append("h2","Local server unavailable","fail");append("p","Check that the Python playground is running.");}
  finally{verify.disabled=false;}
});
load("unsafe");

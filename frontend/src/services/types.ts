export type Profile = 'critical' | 'low' | 'balanced' | 'high'
export type CoreState = 'offline' | 'idle' | 'planning' | 'processing' | 'executing' | 'error'
export type Task = { step_count?:number|null; steps_done?:number|null; uncertain_step?:number|null; id:string; session_id:string; description:string; state:string; result:string|null; error:string|null; created_at:number; started_at:number|null; completed_at:number|null }
export type Message = { role:'user'|'assistant'; content:string }
export type Resources = {
  alerts?:string[];ollama_rss_mib?:number;process_count?:number
  network?:{link_up:boolean;received_kib_s?:number;sent_kib_s?:number}
  windows?:{storage?:string[];hardware?:{Name:string;Count:number}[]}
  sampled_at:number; profile:Profile; uptime_seconds:number; managed_child_processes:number
  cpu:{name:string|null;logical_cores:number;physical_cores:number;utilization_percent:number;frequency_mhz:number|null;temperature_c:number|null}
  ram:{total_gib:number;available_gib:number;used_gib:number;utilization_percent:number;jarvis_tree_mib:number}
  disk:{total_gib:number;free_gib:number}; battery:{percent:number;charging:boolean}|null
  gpu:{name:string|null;utilization_percent:number|null;temperature_c:number|null;dedicated_memory_gib:number|null}
}
export type Model = {id:string;role?:string;engine:string;model:string|null;device:string;installed?:boolean|null;enabled:boolean;configured?:boolean;catalog_entry?:boolean;catalog_only?:boolean;download_automatic?:boolean;minimum_available_gib?:number;context_capacity:number|null;quantization?:string|null;provider_health:string}
export type ModelRun = {id:number;engine:string;model:string;elapsed:number;tokens:number;tokens_per_second:number;status:string}
export type Health = {status:string;worker_alive:boolean;emergency_stop:boolean;framework:string;engine:string;freefall?:boolean}
export type OperationEvent = {id:number;task_id:string;type:string;created_at:number;payload:{type:string;reason?:string;engine?:string;model?:string;tool?:string;error?:string;elapsed?:number;output_tokens?:number;tokens_per_second?:number;approval_id?:string;prompt?:string;decision?:boolean}}
export type Tool = {approval_policy?:'auto'|'ask'|'git'|null;enabled?:boolean;available?:boolean;name:string;description:string;category:string;source?:string;integration_status?:string}
export type KnowledgeDocument = {id:number;name:string;byte_count:number;created_at:number}

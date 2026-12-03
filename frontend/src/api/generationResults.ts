import { apiClient } from './runtime';
export interface QuizModel {id:string;label:string;baseModel:string;trainingDescription:string;runtimeModel:string|null;runtimeStatus:string;artifactSha256:string|null}
export interface GenerationItem {id:string;quizId:string|null;topicId?:string|null;modelId:string;title:string;origin:string;parseStatus:string;errorMessage:string|null;rawLength:number;questionCount:number;createdAt:string}
export interface GenerationQuestion {prompt:string;explanation?:string;options:Array<{text:string;correct:boolean|null}>}
export interface GenerationDetail {item:GenerationItem;raw:string;questions:GenerationQuestion[];metadata:Record<string,unknown>}
export interface GenerationPage {items:GenerationItem[];total:number;page:number;size:number}
export const generationResultsApi={
  models:()=>apiClient.request<QuizModel[]>('/quiz-generation-results/models'),
  list:(params:{quizId?:string;modelId?:string;query?:string;page?:number})=>{
    const query=new URLSearchParams();for(const [k,v] of Object.entries(params))if(v!==undefined&&v!=='')query.set(k,String(v));
    return apiClient.request<GenerationPage>('/quiz-generation-results?'+query.toString());
  },
  detail:(id:string)=>apiClient.request<GenerationDetail>('/quiz-generation-results/'+id),
};

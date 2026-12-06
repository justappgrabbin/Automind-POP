/** Older embedded Node libraries lack two standards globals used by donor code. */
import { webcrypto } from 'node:crypto';
if(!globalThis.crypto) Object.defineProperty(globalThis,'crypto',{value:webcrypto,configurable:true});
if(!globalThis.CustomEvent){
  class EmbeddedCustomEvent extends Event{
    #detail;
    constructor(type,options={}){super(type,options);this.#detail=options?.detail??null;}
    get detail(){return this.#detail;}
  }
  Object.defineProperty(globalThis,'CustomEvent',{value:EmbeddedCustomEvent,configurable:true});
}

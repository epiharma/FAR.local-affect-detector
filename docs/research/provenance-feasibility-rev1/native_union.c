/* RESEARCH ONLY: private-buffer scalar interval union, no Python API or CRT. */
typedef unsigned __int64 U;
typedef struct {U group;U start;U stop;} Range;
static int less(Range a,Range b){return a.group<b.group||(a.group==b.group&&(a.start<b.start||(a.start==b.start&&a.stop<b.stop)));}
static void swap(Range *a,Range *b){Range t=*a;*a=*b;*b=t;}
static void sift(Range *a,U n,U root){
    for(;;){U child=root*2+1;if(child>=n)return;
        if(child+1<n&&less(a[child],a[child+1]))child++;
        if(!less(a[root],a[child]))return;swap(a+root,a+child);root=child;}
}
__declspec(dllexport) U merge_ranges(Range *a,U n,Range *out){
    U i,m=0;if(!n)return 0;
    for(i=n/2;i>0;i--)sift(a,n,i-1);
    for(i=n-1;i>0;i--){swap(a,a+i);sift(a,i,0);}
    for(i=0;i<n;i++){
        if(m&&out[m-1].group==a[i].group&&a[i].start<=out[m-1].stop){if(a[i].stop>out[m-1].stop)out[m-1].stop=a[i].stop;}
        else{out[m].group=a[i].group;out[m].start=a[i].start;out[m].stop=a[i].stop;m++;}
    }return m;
}

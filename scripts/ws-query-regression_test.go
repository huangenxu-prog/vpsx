package v2raywebsocket

import (
    "context"
    "crypto/sha1"
    "encoding/base64"
    "fmt"
    "net"
    "net/http"
    "net/http/httptest"
    "testing"
    "time"

    "github.com/sagernet/sing-box/option"
    M "github.com/sagernet/sing/common/metadata"
)

func TestShallowWSQueryHandshake(t *testing.T) {
    const want = "/msg?e=TEST%2FVALUE&x=1"
    requests := make(chan string, 1)
    server := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
        requests <- r.RequestURI
        if r.RequestURI != want {
            http.Error(w, "wrong request target", http.StatusBadRequest)
            return
        }
        conn, rw, err := w.(http.Hijacker).Hijack()
        if err != nil { return }
        defer conn.Close()
        digest := sha1.Sum([]byte(r.Header.Get("Sec-WebSocket-Key") + "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"))
        fmt.Fprintf(rw, "HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: %s\r\n\r\n", base64.StdEncoding.EncodeToString(digest[:]))
        rw.Flush()
    }))
    defer server.Close()
    addr := server.Listener.Addr().String()
    transport, err := NewClient(context.Background(), nil, M.ParseSocksaddr(addr), option.V2RayWebsocketOptions{Path: want}, nil)
    if err != nil { t.Fatal(err) }
    client := transport.(*Client)
    conn, err := net.DialTimeout("tcp", addr, 5*time.Second)
    if err != nil { t.Fatal(err) }
    defer conn.Close()
    upgraded, err := client.upgrade(context.Background(), conn, &client.requestURL, client.headers)
    select {
    case got := <-requests:
        if got != want {
            t.Fatalf("WS_QUERY_MISMATCH got=%q want=%q handshake=%v", got, want, err)
        }
    case <-time.After(5*time.Second):
        t.Fatal("local handshake did not receive a request")
    }
    if err != nil { t.Fatal(err) }
    upgraded.Close()
}

func TestShallowWSQueryRequestURI(t *testing.T) {
    for _, tc := range []struct{ input, want string }{
        {"/msg?e=TEST", "/msg?e=TEST"},
        {"/?e=TEST", "/?e=TEST"},
        {"/msg", "/msg"},
        {"", "/"},
        {"/msg?", "/msg?"},
        {"/msg?e=TEST%2FVALUE&x=1&x=2", "/msg?e=TEST%2FVALUE&x=1&x=2"},
        {"/msg%3Fliteral", "/msg%3Fliteral"},
    } {
        transport, err := NewClient(context.Background(), nil, M.ParseSocksaddr("127.0.0.1:80"), option.V2RayWebsocketOptions{Path: tc.input}, nil)
        if err != nil { t.Fatal(err) }
        client := transport.(*Client)
        if got := client.requestURL.RequestURI(); got != tc.want {
            t.Errorf("input=%q got=%q want=%q", tc.input, got, tc.want)
        }
    }
}
